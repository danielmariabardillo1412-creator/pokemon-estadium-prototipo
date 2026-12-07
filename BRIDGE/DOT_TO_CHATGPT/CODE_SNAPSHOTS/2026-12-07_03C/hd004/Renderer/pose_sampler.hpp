#pragma once
#include "hd_scene.hpp"
#include <algorithm>
#include <functional>
#include <limits>

namespace stadium_hd {
namespace anim {
using namespace fastgltf;
using namespace fastgltf::math;
struct Frame {
    std::vector<nmat4x4> transform;
    std::vector<std::vector<num>> weights;
};
struct Keys {size_t a,b;num f,dt;};
inline Keys Span(const std::vector<num>& times,num t) {
    if(times.empty()||!std::isfinite(t))throw std::runtime_error("Invalid animation time");
    if(t<=times.front())return {0,0,0,0};
    if(t>=times.back()){auto i=times.size()-1;return {i,i,0,0};}
    const auto b=size_t(std::upper_bound(times.begin(),times.end(),t)-times.begin());const auto a=b-1;
    const auto dt=times[b]-times[a];
    if(dt<=0)throw std::runtime_error("Invalid animation key interval");
    return {a,b,(t-times[a])/dt,dt};
}
template<class T>
T Hermite(T p0,T out,T p1,T in,const Keys& k) {
    const auto u=k.f,u2=u*u,u3=u2*u;
    return p0*(2*u3-3*u2+1)+out*((u3-2*u2+u)*k.dt)+p1*(-2*u3+3*u2)+in*((u3-u2)*k.dt);
}
template<class T>
std::vector<T> Read(const Asset& a,size_t accessor) {
    std::vector<T> out;
    iterateAccessor<T>(a,a.accessors.at(accessor),[&](const T& v){out.push_back(v);});
    return out;
}
template<class T>
T Sample(const std::vector<T>& v,size_t n,const Keys& k,AnimationInterpolation ip) {
    if(ip==AnimationInterpolation::CubicSpline) {
        if(v.size()!=n*3)throw std::runtime_error("Invalid cubic spline count");
        if(k.a==k.b)return v[3*k.a+1];
        return Hermite(v[3*k.a+1],v[3*k.a+2],v[3*k.b+1],v[3*k.b],k);
    }
    if(v.size()!=n)throw std::runtime_error("Invalid sampler output count");
    return ip==AnimationInterpolation::Step || k.a==k.b ? v[k.a] : v[k.a]*(1-k.f)+v[k.b]*k.f;
}
inline Frame Pose(const Asset& a,size_t scene,std::optional<size_t> clip,num seconds) {
    std::vector<std::variant<TRS,nmat4x4>> local;
    Frame frame;
    frame.transform.resize(a.nodes.size());
    frame.weights.resize(a.nodes.size());
    for(size_t i=0;i<a.nodes.size();++i) {
        const auto& node=a.nodes[i];local.push_back(node.transform);
        auto& w=frame.weights[i];
        if(!node.weights.empty())w.assign(node.weights.begin(),node.weights.end());
        else if(node.meshIndex) {
            const auto& mesh=a.meshes.at(*node.meshIndex);
            w.assign(mesh.weights.begin(),mesh.weights.end());
            if(!mesh.primitives.empty()&&w.empty())w.resize(mesh.primitives.front().targets.size(),0);
        }
    }
    if(clip) {
      const auto& c=a.animations.at(*clip);
      for(const auto& ch:c.channels) {
        if(!ch.nodeIndex)continue;
        const auto id=*ch.nodeIndex;
        auto& loc=local.at(id);
        const auto& sampler=c.samplers.at(ch.samplerIndex);
        const auto t=Read<num>(a,sampler.inputAccessor);
        const auto k=Span(t,seconds);
        const auto ip=sampler.interpolation;
        if(ch.path==AnimationPath::Weights) {
            auto values=Read<num>(a,sampler.outputAccessor);
            auto& w=frame.weights.at(id);
            if(w.empty())throw std::runtime_error("Morph animation has no morph targets");
            const auto records=t.size()*(ip==AnimationInterpolation::CubicSpline?3:1);
            if(values.size()!=records*w.size())throw std::runtime_error("Morph sampler count mismatch");
            for(size_t j=0;j<w.size();++j) {
                std::vector<num> track(records);
                for(size_t k2=0;k2<records;++k2)track[k2]=values[k2*w.size()+j];
                w[j]=Sample(track,t.size(),k,ip);
            }
            continue;
        }
        auto* trs=std::get_if<TRS>(&loc);
        if(!trs)throw std::runtime_error("Animated TRS node has a matrix override");
        if(ch.path==AnimationPath::Rotation) {
            const auto values=Read<nvec4>(a,sampler.outputAccessor);
            if(ip==AnimationInterpolation::Linear&&k.a!=k.b) {
              if(values.size()!=t.size())throw std::runtime_error("Rotation sampler count mismatch");
              auto q=[](const nvec4& v){return normalize(nquat(v[0],v[1],v[2],v[3]));};
              trs->rotation=slerp(q(values[k.a]),q(values[k.b]),k.f);
            } else {
              const auto v=Sample(values,t.size(),k,ip);
              trs->rotation=normalize(nquat(v[0],v[1],v[2],v[3]));
            }
        } else {
            const auto v=Sample(Read<nvec3>(a,sampler.outputAccessor),t.size(),k,ip);
            if(ch.path==AnimationPath::Translation)trs->translation=v;
            else if(ch.path==AnimationPath::Scale)trs->scale=v;
        }
      }
    }
    std::vector<uint8_t> visited(a.nodes.size());
    std::function<void(size_t,const nmat4x4&)> recurse=[&](size_t i,const nmat4x4& parent) {
        if(visited.at(i))throw std::runtime_error("Cycle or duplicate scene node");
        visited[i]=1;
        const auto* trs=std::get_if<TRS>(&local.at(i));
        const auto m=trs?scale(rotate(translate(nmat4x4(),trs->translation),trs->rotation),trs->scale):std::get<nmat4x4>(local.at(i));
        frame.transform[i]=parent*m;
        for(auto j:a.nodes[i].children)recurse(j,frame.transform[i]);
    };
    for(auto i:a.scenes.at(scene).nodeIndices)recurse(i,nmat4x4());
    return frame;
}
inline std::vector<nmat4x4> Palette(const Asset& a,const Frame& f,size_t meshNode) {
    const auto& mesh=a.nodes.at(meshNode);
    if(!mesh.skinIndex)return {};
    const auto& skin=a.skins.at(*mesh.skinIndex);
    std::vector<nmat4x4> bind(skin.joints.size());
    if(skin.inverseBindMatrices)bind=Read<nmat4x4>(a,*skin.inverseBindMatrices);
    if(bind.size()<skin.joints.size())throw std::runtime_error("Short inverse bind matrix accessor");
    const auto& m=f.transform.at(meshNode);
    if(std::fabs(determinant(m))<1e-10f)throw std::runtime_error("Singular skin mesh transform");
    const auto im=inverse(m);
    std::vector<nmat4x4> out;
    for(size_t j=0;j<skin.joints.size();++j)out.push_back(im*f.transform.at(skin.joints[j])*bind[j]);
    return out;
}
}
}


#include "vertex_streams.hpp"
#include "pose_sampler.hpp"
#include "material_state_dx11.hpp"
#include "scoped_pipeline_dx11.hpp"
#ifdef HD004_EXPLICIT_ROLE_CONTRACT
#include "../Audit004_Roles/roles_pose.hpp"
#include "../Audit004_Roles/verified_glb_windows.hpp"
#endif
#ifdef HD005_MATERIAL_MOTION_PROBE
#include "../Audit005_MaterialMotion/offset_pilot.hpp"
#endif
#ifdef HD005_COMPOSITION_PROBE
#include "composition_shader.hpp"
#endif
#ifdef HD005_GAS_DEPTH_OBSERVE
#include "../Audit004_CommonLighting/USUM/SmokeDx11/HostOverlay/gas_host_stamp.hpp"
#endif
#ifdef HD005_SCENE_LIGHT_CALIBRATION
#include "../Audit004_CommonLighting/SceneAuthority/actor_coefficients.hpp"
#endif
#ifdef HD005_FIRE_BATTLE_PROBE
#include "../Audit004_SpecialMaterials/FireEvidence/Magmar/fire_battle_probe.hpp"
#endif
#include <d3dcompiler.h>
#include <wincodec.h>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <limits>
#include <span>
#include <unordered_map>

namespace {
using namespace stadium_hd;
void Check(HRESULT h,const char* where) { if(FAILED(h)) throw std::runtime_error(std::string(where)+" "+std::to_string(h)); }
struct CoScope {
    HRESULT status=CoInitializeEx(nullptr,COINIT_MULTITHREADED);
    ~CoScope(){if(SUCCEEDED(status))CoUninitialize();}
};
std::span<const std::byte> Bytes(const fastgltf::DataSource& s) {
    if(auto p=std::get_if<fastgltf::sources::Array>(&s))return {p->bytes.data(),p->bytes.size()};
    if(auto p=std::get_if<fastgltf::sources::Vector>(&s))return p->bytes;
    if(auto p=std::get_if<fastgltf::sources::ByteView>(&s))return p->bytes;
    throw std::runtime_error("Image/buffer storage is unsupported");
}
std::span<const std::byte> Bytes(const fastgltf::Asset& a,size_t i) {
    const auto& s=a.images.at(i).data;
    if(auto bv=std::get_if<fastgltf::sources::BufferView>(&s)) {
        const auto& view=a.bufferViews.at(bv->bufferViewIndex);
        const auto bytes=Bytes(a.buffers.at(view.bufferIndex).data);
        if(view.byteOffset>bytes.size()||view.byteLength>bytes.size()-view.byteOffset)throw std::runtime_error("Image outside buffer");
        return bytes.subspan(view.byteOffset,view.byteLength);
    }
    return Bytes(s);
}
template<class T> ComPtr<ID3D11Buffer> Buffer(ID3D11Device* d,const std::vector<T>& data,UINT role) {
    if(data.empty()||data.size()>UINT_MAX/sizeof(T))throw std::runtime_error("Bad GPU stream size");
    D3D11_BUFFER_DESC b{};b.ByteWidth=UINT(sizeof(T)*data.size());b.Usage=D3D11_USAGE_IMMUTABLE;b.BindFlags=role;
    D3D11_SUBRESOURCE_DATA init{};init.pSysMem=data.data();
    ComPtr<ID3D11Buffer> result;Check(d->CreateBuffer(&b,&init,result.GetAddressOf()),"buffer");return result;
}
struct V {float pos[3], uv0[2], uv1[2], normal[3], tangent[4];uint32_t j[4];float w[4],color[4];};
struct alignas(16) SkinCB {
    std::array<fastgltf::math::nmat4x4,256> joints, jointNormals;
    float fit[4];
    UINT on,unused0,unused1,unused2;
    SkinCB():fit{},on(0),unused0(0),unused1(0),unused2(0){}
};
struct alignas(16) Params {
    float mp[16],value[4],uvA[4],uvB[4],emissive[4],emA[4],emB[4];
    UINT texcoord, mode, enableTex, encode;
    UINT ecoord, enableEm, debugChannel, auxCoord;
    float auxA[4],auxB[4];
    UINT enableAux, auxComponent, auxPad0, auxPad1;
    struct alignas(16) PbrMap {float a[4],b[4];UINT coord,on,unused0,unused1;} maps[6];
    float pbr[4], optical[4], eye[4];
#ifdef HD005_SCENE_LIGHT_CALIBRATION
    float lightA[4],lightB[4],energyA[4],energyB[4],ambientHypothesis[4];
#endif
};
struct Primitive {
    ComPtr<ID3D11Buffer> vb,ib;
    ComPtr<ID3D11ShaderResourceView> base,em,aux;
    ComPtr<ID3D11SamplerState> sample,esample,auxSample;
    std::array<ComPtr<ID3D11ShaderResourceView>,6> pbrView;
    std::array<ComPtr<ID3D11SamplerState>,6> pbrSampler;
    ComPtr<ID3D11BlendState> blend;
    ComPtr<ID3D11DepthStencilState> depth;
    ComPtr<ID3D11RasterizerState> raster;
    UINT count=0;
    Params args{};
    std::unique_ptr<SkinCB> skin;
    size_t skinNode=SIZE_MAX;
#ifdef HD005_FIRE_BATTLE_PROBE
    unsigned fireLayer=0;
#endif
#ifdef HD005_MATERIAL_MOTION_PROBE
    size_t motionMaterial=SIZE_MAX;
    std::array<float,2> baseOffsets{};
#endif
    std::array<float,3> center{};
};
static constexpr char source[]=R"(
struct PbrMap { float4 a,b; uint4 meta; };
cbuffer Material : register(b0) {
 row_major float4x4 projection;
 float4 value, uvA, uvB, emissive, emA, emB;
 uint texcoord, mode, enableTex, encode;
 uint ecoord, enableEm, debugChannel, auxCoord;
 float4 auxA,auxB;
 uint enableAux, auxComponent, auxPad0, auxPad1;
 PbrMap maps[6];
 float4 pbr, optical, eye;
#ifdef HD005_SCENE_LIGHT_CALIBRATION
 float4 lightA,lightB,energyA,energyB,ambientHypothesis;
#endif
};
Texture2D baseTex : register(t0); Texture2D emTex : register(t1);
SamplerState baseSampler : register(s0); SamplerState emSampler : register(s1);
Texture2D mrTex : register(t2); SamplerState mrSam : register(s2);
Texture2D nTex : register(t3); SamplerState nSam : register(s3);
Texture2D aoTex : register(t4); SamplerState aoSam : register(s4);
Texture2D coatTex : register(t5); SamplerState coatSam : register(s5);
Texture2D coatRTex : register(t6); SamplerState coatRSam : register(s6);
Texture2D coatNTex : register(t7); SamplerState coatNSam : register(s7);
cbuffer Skin : register(b1) { row_major float4x4 skinJoints[256]; row_major float4x4 skinNormals[256]; float4 fit; uint skinOn, skinUnused0, skinUnused1, skinUnused2; };
struct In { float3 p: POSITION; float2 uv0:TEXCOORD0; float2 uv1:TEXCOORD1; float3 n:NORMAL; float4 t:TANGENT; uint4 j:BLENDINDICES0; float4 w:BLENDWEIGHT0;float4 color:COLOR0; };
struct Out { float4 p:SV_Position; float2 uv0:TEXCOORD0; float2 uv1:TEXCOORD1; float3 xyz:TEXCOORD2; float3 n:TEXCOORD3; float4 t:TEXCOORD4;float4 color:COLOR0; };
Out VS(In v) {
 Out o;
 float3 p=v.p,n=v.n;float4 t=v.t;
 if(skinOn) {
  float4x4 m=skinJoints[v.j.x]*v.w.x + skinJoints[v.j.y]*v.w.y + skinJoints[v.j.z]*v.w.z + skinJoints[v.j.w]*v.w.w;
  p=(mul(float4(p,1),m).xyz-fit.xyz)*fit.w;
  // Same blend order as Khronos Sample Renderer: weight each joint normal matrix.
  float4x4 normalM=skinNormals[v.j.x]*v.w.x + skinNormals[v.j.y]*v.w.y + skinNormals[v.j.z]*v.w.z + skinNormals[v.j.w]*v.w.w;
  float det=dot(m[0].xyz,cross(m[1].xyz,m[2].xyz));
  n=mul(float4(n,0),normalM).xyz;
  t.xyz=mul(float4(t.xyz,0),m).xyz;
  if(det<0)t.w=-t.w;
 }
 o.p=mul(float4(p,1),projection); o.p.z=.5*(o.p.z+o.p.w);
 o.uv0=v.uv0; o.uv1=v.uv1; o.xyz=p; o.n=n; o.t=t;o.color=v.color; return o;
}
float2 UV(uint coord, Out o, float4 a,float4 b) {
 float3 q=float3(coord==0?o.uv0:o.uv1,1);
 return float2(dot(q,a.xyz),dot(q,b.xyz));
}
float3 ToSrgb(float3 c) { c=saturate(c); return lerp(12.92*c,1.055*pow(c,1.0/2.4)-0.055,step(0.0031308,c)); }
// Directional, no-IBL diagnostic of the Khronos glTF metallic/roughness and clearcoat model.
// GGX Smith joint / Trowbridge-Reitz and Schlick terms adapted from glTF-Sample-Renderer brdf.glsl
// KhronosGroup/glTF-Sample-Renderer, commit 13c0cea, Apache-2.0; see accompanying notice.
float3 Fsch(float3 f0,float d) { float x=saturate(1-d), x2=x*x; return f0+(1-f0)*(x2*x2*x); }
float Vggx(float nl,float nv,float a2) {
 float z=nl*sqrt(nv*nv*(1-a2)+a2)+nv*sqrt(nl*nl*(1-a2)+a2);
 return z>0?0.5/z:0;
}
float Dggx(float nh,float a2) {float f=nh*nh*(a2-1)+1; return a2/max(3.14159265*f*f,1e-8);}
float3 SafeN(float3 n,float3 backup) {float s=dot(n,n); return s>1e-12?n*rsqrt(s):backup;}
float2 Muv(int i,Out o){return UV(maps[i].meta.x,o,maps[i].a,maps[i].b);}
float3 SurfaceNormal(Out o,float3 N,float2 uv,float3 val,float strength) {
 float3 T=o.t.xyz; float hand=o.t.w;
 if (dot(T,T)<1e-8) {
  float2 g1=ddx(uv),g2=ddy(uv);
  float det=g1.x*g2.y-g1.y*g2.x;
  T=abs(det)>1e-9?(ddx(o.xyz)*g2.y-ddy(o.xyz)*g1.y)/det:float3(1,0,0);
  float3 B=abs(det)>1e-9?(ddy(o.xyz)*g1.x-ddx(o.xyz)*g2.x)/det:float3(0,1,0);
  hand=dot(cross(N,T),B)<0?-1:1;
 }
 T=SafeN(T-N*dot(N,T),abs(N.x)<.8?SafeN(cross(N,float3(1,0,0)),float3(0,1,0)):float3(0,1,0));
 float3 v=val*2-1;v.xy*=strength;
 return SafeN(v.x*T+v.y*cross(N,T)*hand+v.z*N,N);
}
float3 DirectBRDF(float3 base,float met,float rough,float3 n,float3 nc,float coat,float coatR,float3 V,float3 L) {
 float3 h=SafeN(V+L,V);
 float nv=saturate(dot(n,V)),nl=saturate(dot(n,L)),nh=saturate(dot(n,h)),vh=saturate(dot(V,h));
 float a2=pow(max(rough,.04),4);
 float3 f=Fsch(lerp(float3(.04,.04,.04),base,met),vh);
 float3 main=(((1-f)*base*(1-met)/3.14159265) + f*Dggx(nh,a2)*Vggx(nl,nv,a2))*nl;
 float cv=saturate(dot(nc,V)),cl=saturate(dot(nc,L)),ch=saturate(dot(nc,h)),cr2=pow(max(coatR,.04),4);
 float cc=Fsch(float3(.04,.04,.04),vh).r;
 return main*(1-coat*cc) + coat*cc*Dggx(ch,cr2)*Vggx(cl,cv,cr2)*cl;
}
float4 PS(Out o,bool front:SV_IsFrontFace):SV_Target {
 float4 c=value*o.color;
 if(enableTex!=0) {
  float2 uv=UV(texcoord,o,uvA,uvB);
  c*=debugChannel==10?baseTex.SampleLevel(baseSampler,uv,0):baseTex.Sample(baseSampler,uv);
 }
 if(mode==1 && c.a<uvA.w) discard;
 if(mode!=2) c.a=1;
 if(debugChannel==13||debugChannel==14) {
  // Orthogonal RGB tags reveal averaging at material boundaries. Diagnostic
  // only: preserve the normal fragment's alpha test, depth and blend state.
  uint bits=auxComponent;
  float3 bytes=float3((bits&1)?237:19,(bits&2)?237:19,(bits&4)?237:19)/255.0;
  if(debugChannel==14)bytes=1-bytes;
  if(encode==0)bytes=float3(bytes.x<=.04045?bytes.x/12.92:pow((bytes.x+.055)/1.055,2.4),
                           bytes.y<=.04045?bytes.y/12.92:pow((bytes.y+.055)/1.055,2.4),
                           bytes.z<=.04045?bytes.z/12.92:pow((bytes.z+.055)/1.055,2.4));
  return float4(bytes,c.a);
 }
 if(debugChannel==11||debugChannel==12) {
  // Byte-coded readback of the base texture's actual transformed UV.
  // Distinguish invalid/out-of-range pixels; never silently wrap them.
  float2 uv=UV(texcoord,o,uvA,uvB);
  float q=debugChannel==11?uv.x:uv.y;
  bool valid=enableTex!=0&&isfinite(q)&&q>=-2&&q<=2;
  uint word=valid?(uint)round((q+2)*(65535.0/4.0)):0;
  float3 bytes=float3(word>>8,word&255,valid?251:250)/255.0;
  if(encode==0)bytes=float3(bytes.x<=.04045?bytes.x/12.92:pow((bytes.x+.055)/1.055,2.4),
                           bytes.y<=.04045?bytes.y/12.92:pow((bytes.y+.055)/1.055,2.4),
                           bytes.z<=.04045?bytes.z/12.92:pow((bytes.z+.055)/1.055,2.4));
  return float4(bytes,c.a);
 }
 if(debugChannel==9) c.rgb=float3(.70,.70,.70);
#ifdef HD005_COMPOSITION_SHADER
 else if(debugChannel==15) {
  float3 face=SafeN(cross(ddy(o.xyz),ddx(o.xyz)),float3(0,0,1));
  float3 N=SafeN(o.n,face)*(front?1:-1);
  float2 nuv=Muv(1,o);
  float3 neutral=SurfaceNormal(o,N,nuv,float3(.5,.5,1),1.);
  float3 tangent=SurfaceNormal(o,N,nuv,float3(1,.5,.5),1.);
  float3 bitangent=SurfaceNormal(o,N,nuv,float3(.5,1,.5),1.);
  float3x3 tbn=transpose(float3x3(tangent,bitangent,neutral));
  CompositionInput input=(CompositionInput)0;
  input.base=c.rgb;
  input.ao=aoTex.Sample(aoSam,Muv(2,o)).r;
  input.normalRG=nTex.Sample(nSam,nuv).rg;
  input.specularMask=mrTex.Sample(mrSam,Muv(0,o)).r;
  input.layerRGB=coatTex.Sample(coatSam,Muv(3,o)).rgb;
  input.layerSpecular=optical.xyz;
  input.emission=0;
  input.flags=(uint)optical.w;
  float3 V=SafeN(eye.xyz-o.xyz,float3(0,0,1));
  CompositionOutput y=ComposeMaterial(input,tbn,V,float3(-.5,.70710678,.5));
#ifdef HD005_SCENE_LIGHT_CALIBRATION
  if(ambientHypothesis.w!=0) {
   // Numerical replay under two explicitly different transfers of the captured
   // legacy coefficients. Do not select either as linear radiance by default.
   CompositionLight a; a.ambientLinear=ambientHypothesis.rgb;
   a.directLinear=energyA.rgb;a.towardLight=lightA.xyz;a.specularIlluminance=0;
   CompositionLight b=a;b.ambientLinear=0;b.directLinear=energyB.rgb;b.towardLight=lightB.xyz;
   const CompositionOutput response=ComposeMaterialWithFill(input,tbn,V,a,b,true);
   y.rgb=response.direct+response.ambient+y.specular+y.emission;
  }
#endif
  // Chart values are numerical transfer controls, never defaults for materials.
  c.rgb=auxPad0==1?float3(.18,.50,.75):y.rgb;
 }
#endif
 else if(debugChannel==8) {
  float3 n=SafeN(o.n,SafeN(cross(ddy(o.xyz),ddx(o.xyz)),float3(0,0,1)))*(front?1:-1);
  c.rgb=n*.5+.5;
 } else if(debugChannel==7&&optical.w==0) {
  float3 face=SafeN(cross(ddy(o.xyz),ddx(o.xyz)),float3(0,0,1));
  float3 N=SafeN(o.n,face)*(front?1:-1);
  float3 baseNormal=maps[1].meta.y!=0?SurfaceNormal(o,N,Muv(1,o),nTex.Sample(nSam,Muv(1,o)).rgb,optical.x):N;
  float3 coatNormal=maps[5].meta.y!=0?SurfaceNormal(o,N,Muv(5,o),coatNTex.Sample(coatNSam,Muv(5,o)).rgb,optical.y):N;
  float4 mr=maps[0].meta.y!=0?mrTex.Sample(mrSam,Muv(0,o)):1;
  float coat=pbr.z*(maps[3].meta.y!=0?coatTex.Sample(coatSam,Muv(3,o)).r:1);
  float coatR=pbr.w*(maps[4].meta.y!=0?coatRTex.Sample(coatRSam,Muv(4,o)).g:1);
  float ao=maps[2].meta.y!=0?lerp(1,aoTex.Sample(aoSam,Muv(2,o)).r,optical.z):1;
  float3 V=SafeN(eye.xyz-o.xyz,float3(0,0,1));
  float3 lit=DirectBRDF(c.rgb,pbr.x*mr.b,pbr.y*mr.g,baseNormal,coatNormal,coat,coatR,V,float3(-.5,.70710678,.5));
  lit+=.5*DirectBRDF(c.rgb,pbr.x*mr.b,pbr.y*mr.g,baseNormal,coatNormal,coat,coatR,V,float3(.49999984,-.70710687,-.50000003));
  c.rgb=lit+(enableEm!=0?emissive.rgb*emTex.Sample(emSampler,UV(ecoord,o,emA,emB)).rgb:emissive.rgb);
 } else if(debugChannel==1) c.rgb=enableEm==0?float3(0,0,0):emissive.rgb*emTex.Sample(emSampler,UV(ecoord,o,emA,emB)).rgb;
 else if(debugChannel>=2&&debugChannel<=6) {
  float4 v=enableAux!=0?mrTex.Sample(mrSam,UV(auxCoord,o,auxA,auxB)):float4(1,1,1,1);
  if(debugChannel==4) c.rgb=v.rgb;
  else if(auxComponent==0)c.rgb=(1.0+auxA.w*(v.r-1.0)).xxx;
  else if(auxComponent==1)c.rgb=(auxB.w*v.g).xxx;
  else c.rgb=(auxB.w*v.r).xxx;
 } else if(enableEm!=0)c.rgb+=emissive.rgb*emTex.Sample(emSampler,UV(ecoord,o,emA,emB)).rgb;
 if(encode!=0) c.rgb=ToSrgb(c.rgb);
 return c;
}
float4 PS_Centroid(Out o,bool front:SV_IsFrontFace):SV_Target {
 o.uv0=EvaluateAttributeCentroid(o.uv0);
 o.uv1=EvaluateAttributeCentroid(o.uv1);
 return PS(o,front);
}
struct SampleOut {float4 actual:SV_Target0;float4 center:SV_Target1;float4 local:SV_Target2;};
SampleOut PS_Samples(Out o,uint prim:SV_PrimitiveID,bool front:SV_IsFrontFace,uint index:SV_SampleIndex) {
 SampleOut s;
 s.actual=PS(o,front);
 float2 uv=UV(texcoord,o,uvA,uvB);
 Out p=o;
 p.uv0=EvaluateAttributeAtSample(o.uv0,index);
 p.uv1=EvaluateAttributeAtSample(o.uv1,index);
 float2 sub=UV(texcoord,p,uvA,uvB);
 float3 srgb=encode!=0?s.actual.rgb:ToSrgb(s.actual.rgb);
 uint3 b=(uint3)round(saturate(srgb)*255);
 s.center=float4(uv,float((b.r<<16)|(b.g<<8)|b.b),float(auxComponent));
 s.local=float4(sub,float(prim),0);
 return s;
}
Texture2DMS<float4,4> sampleCenters : register(t0);
Texture2DMS<float4,4> sampleLocals : register(t1);
RWStructuredBuffer<float4> tapOut : register(u0);
cbuffer TapXY : register(b2) { uint2 tapOrigin; uint2 tapPad; }
[numthreads(5,5,4)]
void CS_Samples(uint3 t:SV_GroupThreadID) {
 uint i=(t.y*5+t.x)*8+t.z*2;
 uint2 xy=tapOrigin+t.xy;
 tapOut[i]=sampleCenters.Load(xy,t.z);
 tapOut[i+1]=sampleLocals.Load(xy,t.z);
}
)";
ComPtr<ID3DBlob> Shader(const char* entry,const char* model) {
    ComPtr<ID3DBlob> object, errors;
#ifdef HD005_COMPOSITION_PROBE
#ifdef HD005_SCENE_LIGHT_CALIBRATION
    const auto shaderText=std::string("#define HD005_SCENE_LIGHT_CALIBRATION 1\n")+stadium_lab_composition+source;
#else
    const auto shaderText=std::string(stadium_lab_composition)+source;
#endif
    const auto hr=D3DCompile(shaderText.data(),shaderText.size(),nullptr,nullptr,nullptr,entry,model,0,0,object.GetAddressOf(),errors.GetAddressOf());
#else
    const auto hr=D3DCompile(source,sizeof(source)-1,nullptr,nullptr,nullptr,entry,model,0,0,object.GetAddressOf(),errors.GetAddressOf());
#endif
    if(FAILED(hr) && errors)throw std::runtime_error(static_cast<const char*>(errors->GetBufferPointer()));
    Check(hr,entry);return object;
}

#ifdef HD004_SAMPLE_TAP
#include "sample_tap_dx11.hpp"
#endif
struct Pass {
#ifdef HD004_SAMPLE_TAP
    ComPtr<ID3D11PixelShader> centroidPs;
#endif
    ComPtr<ID3D11Device> owner;
    ComPtr<ID3D11VertexShader> vs;
    ComPtr<ID3D11PixelShader> ps;
    ComPtr<ID3D11InputLayout> layout;
    ComPtr<ID3D11Buffer> constants,skinConstants;
    std::vector<Primitive> draws;
#ifdef HD005_GAS_DEPTH_OBSERVE
    ComPtr<ID3D11DepthStencilView> lastObservedDsv;
    ComPtr<ID3D11RenderTargetView> lastObservedRtv;
#endif
    std::filesystem::path file;
    size_t unsupported=0, debugMapBindings=0;
    std::array<float,3> origin{};
    float unitScale=1.0f;
    std::unique_ptr<HdScene> definition;
    size_t sceneIndex=0, clipIndex=0;
#ifdef HD005_FIRE_BATTLE_PROBE
    std::unique_ptr<native_fire::FireBattleProbe> fire;
    bool fireCarrier=false,fireWarned=false;
    static constexpr char fireCode[]=
#include "fire_battle_shader.hpp"
    ;
#endif
#ifdef HD005_COMPOSITION_PROBE
    struct Comp {size_t mat;uint32_t flags;std::array<float,3> spec;unsigned chart=0;};
    std::vector<Comp> composition;
    bool colorTransferLogged=false;
#ifdef HD005_SCENE_LIGHT_CALIBRATION
    std::optional<scene_lighting::ReplayLight> replayLight;
#endif
#endif
#ifdef HD005_MATERIAL_MOTION_PROBE
    std::optional<material_motion::OffsetPilot> uvPilot;
#endif
    float first=0,last=0;
    uint64_t previousTick=UINT64_MAX;
    std::array<size_t,5> roleClips{};
    std::vector<std::pair<float,float>> clipBounds;
#ifdef HD004_EXPLICIT_ROLE_CONTRACT
    std::optional<roles::Contract> roleContract;
    HdScene LoadContractAsset(const std::filesystem::path& path,uint32_t dex) {
#ifdef HD005_FIRE_BATTLE_PROBE
        const bool fireRequested=dex==126&&std::getenv("PORT_HD_MAGMAR_FIRE_PROBE");
#endif
        const bool verifyRoles=std::getenv("PORT_FIDELITY_003_ROLES")!=nullptr;
#ifdef HD005_COMPOSITION_PROBE
        char composeName[32];
        std::snprintf(composeName,sizeof(composeName),"PORT_HD_COMP_PROBE_%03u",dex);
        const char* composeFile=std::getenv(composeName);
        if(composeFile&&!verifyRoles)throw std::runtime_error("Composition lab requires role-verified geometry");
#endif
#ifdef HD005_MATERIAL_MOTION_PROBE
        char motionName[32];
        std::snprintf(motionName,sizeof(motionName),"PORT_HD_UV_PROBE_%03u",dex);
        const char* motionFile=std::getenv(motionName);
        if(!verifyRoles&&!motionFile)return HdScene::Load(path);
#else
#ifdef HD005_FIRE_BATTLE_PROBE
        if(!verifyRoles&&!fireRequested)return HdScene::Load(path);
#else
        if(!verifyRoles)return HdScene::Load(path);
#endif
#endif
        auto bytes=roles::ReadGlbBytes(path);
        const auto digest=roles::Sha256(bytes);
#ifdef HD005_FIRE_BATTLE_PROBE
        fireCarrier=fireRequested&&(digest=="b0a2013e2e838897057c89ae193c8f7e5e7d6421ffdadb87eea474ef16589897" ||
                                   digest=="9a83450f84c55b2eed1e3be084f419c537cd2b9677c68d4c6d7adebc2364e7fc");
#endif
        auto data=fastgltf::GltfDataBuffer::FromBytes(bytes.data(),bytes.size());
        if(!data)throw std::runtime_error("Unable to read GLB in verified mode");
        fastgltf::Parser parser(fastgltf::Extensions::KHR_texture_transform |
                                fastgltf::Extensions::KHR_mesh_quantization |
                                fastgltf::Extensions::KHR_materials_unlit |
                                fastgltf::Extensions::KHR_materials_clearcoat);
        auto r=parser.loadGltfBinary(data.get(),path.parent_path(),fastgltf::Options::None);
        if(!r)throw std::runtime_error("Invalid self-contained GLB");
        auto a=std::move(r.get());
        for(const auto& b:a.buffers)
            if(std::holds_alternative<fastgltf::sources::URI>(b.data))throw std::runtime_error("External buffer not in contract digest");
        for(const auto& i:a.images)
            if(std::holds_alternative<fastgltf::sources::URI>(i.data))throw std::runtime_error("External image not in contract digest");
        auto scene=HdScene::FromAsset(std::move(a));
#ifdef HD005_MATERIAL_MOTION_PROBE
        if(motionFile) {
            // Fixed source clip only: do not infer combat events from an export label.
            if(verifyRoles)throw std::runtime_error("UV pilot requires a fixed source clip");
            std::ifstream f(motionFile,std::ios::binary|std::ios::ate);
            if(!f||f.tellg()<=0||f.tellg()>4*1024*1024)throw std::runtime_error("UV pilot file size");
            f.seekg(0);
            std::size_t verifiedClip=SIZE_MAX;
            if(!(f>>verifiedClip)||verifiedClip>=scene.source.animations.size())
                throw std::runtime_error("UV pilot has no exact clip");
            const char* clipEnv=std::getenv("PORT_FIDELITY_003_CLIP");
            if(!clipEnv||std::to_string(verifiedClip)!=clipEnv||!std::getenv("PORT_FIDELITY_003_LIVE"))
                throw std::runtime_error("UV pilot clip must equal skeletal playback selection");
            uvPilot=material_motion::OffsetPilot::read(f,digest,scene.source.materials.size());
            const auto span=roles::ClipSpans(scene.source).at(verifiedClip);
            if(span.first!=0.||std::abs(span.last-uvPilot->clock.last_tick/uvPilot->ticks_per_second)>2.e-6)
                throw std::runtime_error("UV and skeletal pilot durations differ");
        }
#endif
#ifdef HD005_COMPOSITION_PROBE
        if(composeFile) {
            std::ifstream f(composeFile,std::ios::binary|std::ios::ate);
            if(!f||f.tellg()<=0||f.tellg()>1024)throw std::runtime_error("Composition contract size");
            f.seekg(0);
            std::string magic,hash,suffix;
            if(!(f>>magic>>hash)||hash!=digest)throw std::runtime_error("Composition mix identity");
            const bool multi=magic=="STADIUM_HD_COMPOSE_PROBE_3";
            if(!multi&&magic!="STADIUM_HD_COMPOSE_PROBE_1"&&magic!="STADIUM_HD_COMPOSE_PROBE_2")
                throw std::runtime_error("Composition mix schema");
            unsigned count=1;
            if(multi&&(!(f>>count)||count<1||count>16))
                throw std::runtime_error("Composition mix count");
            for(unsigned k=0;k<count;++k) {
                Comp c{};
                if(!(f>>c.mat>>c.flags>>c.spec[0]>>c.spec[1]>>c.spec[2])||
                    c.mat>=scene.materials.size()||(c.flags&64u)==0||c.flags&~79u||
                    std::any_of(c.spec.begin(),c.spec.end(),[](float v){return !std::isfinite(v)||v<0.f||v>1.f;}))
                    throw std::runtime_error("Composition mix provenance or flags not admitted");
                if(magic=="STADIUM_HD_COMPOSE_PROBE_2"&&(!(f>>c.chart)||c.chart!=1))
                    throw std::runtime_error("Invalid composition chart");
                if(std::any_of(composition.begin(),composition.end(),[&](const Comp& prior){return prior.mat==c.mat;}))
                    throw std::runtime_error("Duplicate composition material");
                composition.push_back(c);
            }
            if(f>>suffix)throw std::runtime_error("Unexpected composition data");
        }
#ifdef HD005_SCENE_LIGHT_CALIBRATION
        if(const auto* raw=std::getenv("PORT_HD_LIGHT_REPLAY_CAPTURE")) {
            const std::filesystem::path capture(raw);
            if(std::filesystem::file_size(capture)>4096)throw std::runtime_error("Unbounded replay light capture");
            std::ifstream in(capture);
            auto parsed=scene_lighting::read_replay(in);
            if(!parsed)throw std::runtime_error("Malformed replay light capture");
            if(parsed->dex==dex) {
                if(composition.empty())throw std::runtime_error("Lighting replay has no material probe");
                replayLight=std::move(parsed);
            }
        }
#endif
#endif
        if(verifyRoles) {
            const char* maps=std::getenv("PORT_FIDELITY_004_ROLEMAP_DIR");
            if(!maps)throw std::runtime_error("Verified role map directory is required");
            char mapFile[32];
            std::snprintf(mapFile,sizeof(mapFile),"%03u.rolemap",dex);
            std::ifstream f(std::filesystem::path(maps)/mapFile);
            if(!f)throw std::runtime_error("Role map not found");
            roleContract=roles::Contract::Read(f,digest,roles::ClipSpans(scene.source));
        }
        return scene;
    }
#endif
    explicit Pass(ID3D11Device* d,const std::filesystem::path& path,uint32_t dex):owner(d),file(path) {
#ifdef HD004_EXPLICIT_ROLE_CONTRACT
        auto scene=LoadContractAsset(path,dex);
#else
        (void)dex;
        auto scene=HdScene::Load(path);
#endif
        const char* explicitTime=std::getenv("PORT_FIDELITY_003_CLIP_TIME");
        const bool updating=std::getenv("PORT_FIDELITY_003_LIVE")!=nullptr;
        if((!scene.source.skins.empty()||!scene.source.animations.empty())&&!explicitTime&&!updating)
            throw std::runtime_error("Skin experiment needs an explicit fixed clip time");
        const auto time=explicitTime?std::stof(explicitTime):0.0f;
        const auto defaultScene=scene.source.defaultScene.value_or(0);
        sceneIndex=defaultScene;
        clipIndex=std::getenv("PORT_FIDELITY_003_CLIP")?std::stoul(std::getenv("PORT_FIDELITY_003_CLIP")):0;
        if(updating&&!scene.source.animations.empty()){
            for(const auto& animation:scene.source.animations) {
                float a=FLT_MAX,b=-FLT_MAX;
                for(const auto& sampler:animation.samplers) {
                    auto k=anim::Read<float>(scene.source,sampler.inputAccessor);
                    a=std::min(a,k.front());b=std::max(b,k.back());
                }
                clipBounds.emplace_back(a,b);
            }
            first=clipBounds.at(clipIndex).first;last=clipBounds.at(clipIndex).second;
#ifndef HD004_EXPLICIT_ROLE_CONTRACT
            if(std::getenv("PORT_FIDELITY_003_ROLES")) {
                const std::string fragments[5]={"waitA01","land01","buturi01","damageS01","down01"};
                for(size_t role=0;role<5;++role){
                    size_t found=SIZE_MAX;
                    for(size_t i=0;i<scene.source.animations.size();++i)
                        if(scene.source.animations[i].name.find(fragments[role])!=std::string::npos){
                            if(found!=SIZE_MAX)throw std::runtime_error("Ambiguous native clip mapping");
                            found=i;
                        }
                    if(found==SIZE_MAX)throw std::runtime_error("No native clip for role");
                    roleClips[role]=found;
                }
            }
#endif
        }
        const auto pose=anim::Pose(scene.source,defaultScene,
            scene.source.animations.empty()?std::nullopt:std::optional<size_t>(clipIndex),updating?first:time);
        CoScope co;
        if(FAILED(co.status)&&co.status!=RPC_E_CHANGED_MODE)Check(co.status,"COM");
        ComPtr<IWICImagingFactory> wic;
        Check(CoCreateInstance(CLSID_WICImagingFactory,nullptr,CLSCTX_INPROC_SERVER,IID_PPV_ARGS(wic.GetAddressOf())),"WIC");
        auto v=Shader("VS","vs_4_0"),p=Shader("PS","ps_4_0");
        Check(d->CreateVertexShader(v->GetBufferPointer(),v->GetBufferSize(),nullptr,vs.GetAddressOf()),"vertex shader");
        Check(d->CreatePixelShader(p->GetBufferPointer(),p->GetBufferSize(),nullptr,ps.GetAddressOf()),"pixel shader");
        const D3D11_INPUT_ELEMENT_DESC in[]={
          {"POSITION",0,DXGI_FORMAT_R32G32B32_FLOAT,0,0,D3D11_INPUT_PER_VERTEX_DATA,0},
          {"TEXCOORD",0,DXGI_FORMAT_R32G32_FLOAT,0,12,D3D11_INPUT_PER_VERTEX_DATA,0},
          {"TEXCOORD",1,DXGI_FORMAT_R32G32_FLOAT,0,20,D3D11_INPUT_PER_VERTEX_DATA,0},
          {"NORMAL",0,DXGI_FORMAT_R32G32B32_FLOAT,0,28,D3D11_INPUT_PER_VERTEX_DATA,0},
          {"TANGENT",0,DXGI_FORMAT_R32G32B32A32_FLOAT,0,40,D3D11_INPUT_PER_VERTEX_DATA,0},
          {"BLENDINDICES",0,DXGI_FORMAT_R32G32B32A32_UINT,0,56,D3D11_INPUT_PER_VERTEX_DATA,0},
          {"BLENDWEIGHT",0,DXGI_FORMAT_R32G32B32A32_FLOAT,0,72,D3D11_INPUT_PER_VERTEX_DATA,0},
          {"COLOR",0,DXGI_FORMAT_R32G32B32A32_FLOAT,0,88,D3D11_INPUT_PER_VERTEX_DATA,0}};
        Check(d->CreateInputLayout(in,8,v->GetBufferPointer(),v->GetBufferSize(),layout.GetAddressOf()),"input layout");
        D3D11_BUFFER_DESC cb{};cb.ByteWidth=sizeof(Params);cb.Usage=D3D11_USAGE_DEFAULT;cb.BindFlags=D3D11_BIND_CONSTANT_BUFFER;
        Check(d->CreateBuffer(&cb,nullptr,constants.GetAddressOf()),"params");
        cb.ByteWidth=sizeof(SkinCB);Check(d->CreateBuffer(&cb,nullptr,skinConstants.GetAddressOf()),"skin palette");
        struct Pending {std::vector<V> vertices;std::vector<uint32_t> indices;size_t material;std::vector<fastgltf::math::nmat4x4> palette;size_t node;};
        std::vector<Pending> items;
        std::array<float,3> lo{FLT_MAX,FLT_MAX,FLT_MAX},hi{-FLT_MAX,-FLT_MAX,-FLT_MAX};
        if(scene.source.scenes.empty())throw std::runtime_error("No scene");
        fastgltf::iterateSceneNodes(scene.source,scene.source.defaultScene.value_or(0),fastgltf::math::nmat4x4(),
        [&](const fastgltf::Node& node,const fastgltf::math::nmat4x4& bindLocal){
            using namespace fastgltf::math;
            const size_t id=&node-scene.source.nodes.data();
            const auto& local=pose.transform.at(id);
            if(!node.meshIndex)return;
            for(const auto& prim:scene.source.meshes.at(*node.meshIndex).primitives) {
                auto s=BuildVertexStreams(scene.source,prim);
                if(s.topology!=fastgltf::PrimitiveType::Triangles)throw std::runtime_error("Non-triangle topology");
                if(!prim.targets.empty())throw std::runtime_error("Morphs not applied in this skin pass");
                Pending it{{},std::move(s.indices),prim.materialIndex.value_or(SIZE_MAX),{},id};
                std::vector<fastgltf::math::u32vec4> joints;std::vector<fvec4> weights;
                if(node.skinIndex) {
                    const auto J=prim.findAttribute("JOINTS_0"),W=prim.findAttribute("WEIGHTS_0");
                    if(J==prim.attributes.end()||W==prim.attributes.end()||prim.findAttribute("JOINTS_1")!=prim.attributes.end())
                        throw std::runtime_error("Skin requires one set of four joints and weights");
                    joints=anim::Read<fastgltf::math::u32vec4>(scene.source,J->accessorIndex);
                    weights=anim::Read<fvec4>(scene.source,W->accessorIndex);
                    it.palette=anim::Palette(scene.source,pose,id);
                    if(it.palette.size()>256||it.palette.empty())throw std::runtime_error("Skin palette count unsupported");
                    for(auto& m:it.palette)m=local*m;
                }
                it.vertices.resize(s.positions.size());
                std::vector<fvec4> color4;std::vector<fvec3> color3;
                const auto color=prim.findAttribute("COLOR_0");
                if(color!=prim.attributes.end()) {
                   const auto& value=scene.source.accessors.at(color->accessorIndex);
                   if(value.type==fastgltf::AccessorType::Vec4)color4=anim::Read<fvec4>(scene.source,color->accessorIndex);
                   else if(value.type==fastgltf::AccessorType::Vec3)color3=anim::Read<fvec3>(scene.source,color->accessorIndex);
                   else throw std::runtime_error("Invalid COLOR_0 accessor");
                }
                using namespace fastgltf::math;
                fmat3x3 W(fvec3(local[0][0],local[0][1],local[0][2]),fvec3(local[1][0],local[1][1],local[1][2]),fvec3(local[2][0],local[2][1],local[2][2]));
                const auto det=determinant(W);
                fmat3x3 NW=std::fabs(det)>1e-12f?transpose(inverse(W)):fmat3x3();
                if(det<0 && !it.indices.empty())for(size_t k=0;k+2<it.indices.size();k+=3)std::swap(it.indices[k+1],it.indices[k+2]);
                for(size_t j=0;j<s.positions.size();++j) {
                    const auto& o=s.positions[j];auto& r=it.vertices[j];
                    for(int i=0;i<4;i++)r.color[i]=!color4.empty()?color4.at(j)[i]:(!color3.empty()&&i<3?color3.at(j)[i]:1.f);
                    for(int k=0;k<3;++k) {
                        const float original=bindLocal[0][k]*o[0]+bindLocal[1][k]*o[1]+bindLocal[2][k]*o[2]+bindLocal[3][k];
                        r.pos[k]=it.palette.empty()?local[0][k]*o[0]+local[1][k]*o[1]+local[2][k]*o[2]+local[3][k]:o[k];
                        lo[k]=std::min(lo[k],original);hi[k]=std::max(hi[k],original);
                    }
                    if(!it.palette.empty()) {
                        const auto jv=joints.at(j);const auto wv=weights.at(j);
                        const float sum=wv[0]+wv[1]+wv[2]+wv[3];
                        if(!std::isfinite(sum)||sum<1.e-6f)throw std::runtime_error("Invalid skin weights");
                        for(unsigned u=0;u<4;++u){if(jv[u]>=it.palette.size())throw std::runtime_error("Invalid joint index");r.j[u]=jv[u];r.w[u]=wv[u]/sum;}
                    }
                    if(!s.normals.empty()){
                        const auto& n=s.normals[j];auto result=it.palette.empty()?NW*fvec3(n[0],n[1],n[2]):fvec3(n[0],n[1],n[2]);for(int k=0;k<3;++k)r.normal[k]=result[k];
                    }
                    if(!s.tangents.empty()){
                        const auto& t=s.tangents[j];auto result=it.palette.empty()?W*fvec3(t[0],t[1],t[2]):fvec3(t[0],t[1],t[2]);for(int k=0;k<3;++k)r.tangent[k]=result[k];r.tangent[3]=det<0?-t[3]:t[3];
                    }
                    for(const auto& [n,uv]:s.uv) {
                        if(n==0){r.uv0[0]=uv[j][0];r.uv0[1]=uv[j][1];}
                        else if(n==1){r.uv1[0]=uv[j][0];r.uv1[1]=uv[j][1];}
                    }
                }
                items.emplace_back(std::move(it));
            }
        });
        if(items.empty())throw std::runtime_error("No visible primitives");
        const float span=std::max({hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2]});
        if(!std::isfinite(span)||span<=0)throw std::runtime_error("Invalid bounds");
        const float pivot[3]={(lo[0]+hi[0])*.5f,lo[1],(lo[2]+hi[2])*.5f};
        std::copy_n(pivot,3,origin.begin()); unitScale=2048.f/span;
        const std::string mode=std::getenv("PORT_FIDELITY_003_CHANNEL")?std::getenv("PORT_FIDELITY_003_CHANNEL"):"base";
        std::vector<ComPtr<ID3D11ShaderResourceView>> textures(scene.source.images.size()*2);
        for(auto& it:items) {
            Primitive g;
            for(auto& vtx:it.vertices)for(int k=0;k<3;++k) {
                if(it.palette.empty())vtx.pos[k]=(vtx.pos[k]-pivot[k])*(2048.f/span);
                g.center[k]+=vtx.pos[k]/float(it.vertices.size());
            }
            if(!it.palette.empty()){
                g.skin=std::make_unique<SkinCB>();g.skin->on=1;g.skinNode=it.node;
                std::copy(it.palette.begin(),it.palette.end(),g.skin->joints.begin());
                using namespace fastgltf::math;
                for(size_t j=0;j<it.palette.size();++j) {
                    const auto& m=it.palette[j];
                    if(std::fabs(determinant(m))<1.e-12f)throw std::runtime_error("Singular joint normal matrix");
                    g.skin->jointNormals[j]=transpose(inverse(m));
                }
                std::copy_n(pivot,3,g.skin->fit);g.skin->fit[3]=unitScale;
            }
#ifdef HD005_FIRE_BATTLE_PROBE
            if(fireCarrier&&it.node>=75&&it.node<=78&&
               it.material==(it.node==75?9u:10u)&&it.palette.size()==74)
                g.fireLayer=unsigned(it.node-74);
#endif
            g.vb=Buffer(d,it.vertices,D3D11_BIND_VERTEX_BUFFER);
            if(!it.indices.empty())g.ib=Buffer(d,it.indices,D3D11_BIND_INDEX_BUFFER);
            g.count=UINT(g.ib?it.indices.size():it.vertices.size());
            const fastgltf::Material def;
            const auto& m=it.material==SIZE_MAX?def:scene.source.materials.at(it.material);
            auto st=MaterialState(m.alphaMode,m.alphaCutoff);
            g.args.mode=st.clipAlpha?1:(m.alphaMode==fastgltf::AlphaMode::Blend?2:0);
            g.args.uvA[3]=m.alphaCutoff;
            g.args.debugChannel=mode=="emissive"?1:mode=="clearcoat"?2:mode=="clearrough"?3:mode=="clearnormal"?4:mode=="occlusion"?5:mode=="roughness"?6:mode=="pbr"?7:mode=="normal"?8:0;
#ifdef HD004_SEAM_DIAGNOSTIC
            if(mode=="flat")g.args.debugChannel=9;
            if(mode=="mip0")g.args.debugChannel=10;
#ifdef HD004_UV_READBACK
            if(mode=="uv_u")g.args.debugChannel=11;
            if(mode=="uv_v")g.args.debugChannel=12;
#endif
#endif
            g.args.auxComponent=(g.args.debugChannel==3||g.args.debugChannel==6)?1:(g.args.debugChannel==5?0:2);
#ifdef HD004_SEAM_OWNERSHIP
            if(mode=="material"||mode=="material_neg") {
                const std::string_view name(m.name.data(),m.name.size());
                g.args.debugChannel=mode=="material"?13:14;
                g.args.auxComponent=name=="body"?1:name=="l_eye"?2:name=="r_eye"?3:name=="body_a"?4:name=="body_b"?5:7;
            }
#endif
#ifdef HD004_SAMPLE_TAP
            if(mode=="mip0") {
                const std::string_view name(m.name.data(),m.name.size());
                g.args.auxComponent=name=="body"?1:name=="l_eye"?2:name=="r_eye"?3:7;
            }
#endif
            g.args.auxA[3]=m.occlusionTexture?m.occlusionTexture->strength:1.0f;
            g.args.auxB[3]=g.args.debugChannel==2?(m.clearcoat?m.clearcoat->clearcoatFactor:0):
                            g.args.debugChannel==3?(m.clearcoat?m.clearcoat->clearcoatRoughnessFactor:0):m.pbrData.roughnessFactor;
            g.args.pbr[0]=m.pbrData.metallicFactor;g.args.pbr[1]=m.pbrData.roughnessFactor;
            g.args.pbr[2]=m.clearcoat?m.clearcoat->clearcoatFactor:0;g.args.pbr[3]=m.clearcoat?m.clearcoat->clearcoatRoughnessFactor:0;
            g.args.optical[0]=m.normalTexture?m.normalTexture->scale:1;
            g.args.optical[1]=m.clearcoat&&m.clearcoat->clearcoatNormalTexture?m.clearcoat->clearcoatNormalTexture->scale:1;
            g.args.optical[2]=m.occlusionTexture?m.occlusionTexture->strength:1;g.args.optical[3]=m.unlit?1:0;
#ifdef HD005_COMPOSITION_PROBE
            const auto channelMix=std::find_if(composition.begin(),composition.end(),
                [&](const Comp& c){return c.mat==it.material;});
            if(channelMix!=composition.end()) {
                if(g.args.mode!=0||m.unlit||m.emissiveTexture)throw std::runtime_error("Composition pilot needs an opaque unbaked-AO specimen without emission");
                g.args.debugChannel=15;
                std::copy_n(channelMix->spec.begin(),3,g.args.optical);
                g.args.optical[3]=float(channelMix->flags);
                g.args.auxPad0=channelMix->chart;
            }
#endif
            for(unsigned k=0;k<4;++k)g.args.value[k]=m.pbrData.baseColorFactor[k];
            for(unsigned k=0;k<3;++k)g.args.emissive[k]=m.emissiveFactor[k];
            Check(d->CreateBlendState(&st.blend,g.blend.GetAddressOf()),"blend");
            Check(d->CreateDepthStencilState(&st.depth,g.depth.GetAddressOf()),"depth");
            D3D11_RASTERIZER_DESC raster{};
            raster.FillMode=D3D11_FILL_SOLID;raster.CullMode=m.doubleSided?D3D11_CULL_NONE:D3D11_CULL_BACK;
            raster.FrontCounterClockwise=TRUE;raster.DepthClipEnable=TRUE;raster.ScissorEnable=TRUE;raster.MultisampleEnable=TRUE;
            Check(d->CreateRasterizerState(&raster,g.raster.GetAddressOf()),"raster");
            if(it.material!=SIZE_MAX)for(const auto& [role,map]:scene.materials.at(it.material).maps) {
                const bool emissive=role==TextureRole::Emissive;
                const bool aux=(g.args.debugChannel==2&&role==TextureRole::Clearcoat) ||
                               (g.args.debugChannel==3&&role==TextureRole::ClearcoatRoughness) ||
                               (g.args.debugChannel==4&&role==TextureRole::ClearcoatNormal) ||
                               (g.args.debugChannel==5&&role==TextureRole::Occlusion) ||
                               (g.args.debugChannel==6&&role==TextureRole::MetalRough);
                const int ix=(g.args.debugChannel==7||g.args.debugChannel==15)&&role!=TextureRole::BaseColor&&!emissive?
                    role==TextureRole::MetalRough?0:role==TextureRole::Normal?1:role==TextureRole::Occlusion?2:
                    role==TextureRole::Clearcoat?3:role==TextureRole::ClearcoatRoughness?4:5:-1;
                if(role!=TextureRole::BaseColor && !emissive && !aux && ix<0){++unsupported;continue;}
                if(aux)++debugMapBindings;
                if(map.uv>1)throw std::runtime_error("Raster input has two UV channels only");
                const auto& t=scene.source.textures.at(map.texture);
                if(!t.imageIndex)throw std::runtime_error("Missing primary image");
                const bool data=aux||ix>=0;auto& view=textures.at(*t.imageIndex*2+size_t(data));
                if(!view) {
                    const auto b=Bytes(scene.source,*t.imageIndex);
                    if(b.empty()||b.size()>UINT_MAX)throw std::runtime_error("Encoded texture too large");
                    ComPtr<IWICStream> stream; Check(wic->CreateStream(stream.GetAddressOf()),"WIC stream");
                    Check(stream->InitializeFromMemory((BYTE*) b.data(),DWORD(b.size())),"WIC stream bytes");
                    ComPtr<IWICBitmapDecoder> decoder;
                    Check(wic->CreateDecoderFromStream(stream.Get(),nullptr,WICDecodeMetadataCacheOnLoad,decoder.GetAddressOf()),"image decode");
                    ComPtr<IWICBitmapFrameDecode> frame; Check(decoder->GetFrame(0,frame.GetAddressOf()),"frame decode");
                    ComPtr<IWICFormatConverter> convert;Check(wic->CreateFormatConverter(convert.GetAddressOf()),"convert ctor");
                    Check(convert->Initialize(frame.Get(),GUID_WICPixelFormat32bppRGBA,WICBitmapDitherTypeNone,nullptr,0,WICBitmapPaletteTypeCustom),"RGBA");
                    UINT w=0,h=0;Check(convert->GetSize(&w,&h),"texture size");
                    if(!w||!h||w>8192||h>8192)throw std::runtime_error("Invalid texture dimensions");
                    std::vector<BYTE> rgba(size_t(w)*h*4);
                    Check(convert->CopyPixels(nullptr,w*4,UINT(rgba.size()),rgba.data()),"decode pixels");
                    D3D11_TEXTURE2D_DESC desc{};
                    desc.Width=w;desc.Height=h;desc.MipLevels=0;desc.ArraySize=1;desc.Format=data?DXGI_FORMAT_R8G8B8A8_UNORM:DXGI_FORMAT_R8G8B8A8_UNORM_SRGB;
                    desc.SampleDesc.Count=1;desc.Usage=D3D11_USAGE_DEFAULT;
                    desc.BindFlags=D3D11_BIND_SHADER_RESOURCE|D3D11_BIND_RENDER_TARGET;desc.MiscFlags=D3D11_RESOURCE_MISC_GENERATE_MIPS;
                    ComPtr<ID3D11Texture2D> texture;Check(d->CreateTexture2D(&desc,nullptr,texture.GetAddressOf()),"texture creation");
                    Check(d->CreateShaderResourceView(texture.Get(),nullptr,view.GetAddressOf()),"texture SRV");
                    ComPtr<ID3D11DeviceContext> ctx;d->GetImmediateContext(ctx.GetAddressOf());
                    ctx->UpdateSubresource(texture.Get(),0,nullptr,rgba.data(),w*4,0);ctx->GenerateMips(view.Get());
                }
                const auto ss=SamplerDesc(map);
                if(ix>=0) {
                    Check(d->CreateSamplerState(&ss,g.pbrSampler[ix].GetAddressOf()),"pbr sampler");g.pbrView[ix]=view;
                    auto& b=g.args.maps[ix];b.coord=UINT(map.uv);b.on=1;std::copy_n(map.uvAffine.begin(),3,b.a);
                    std::copy_n(map.uvAffine.begin()+3,3,b.b);++debugMapBindings;
                    continue;
                }
                Check(d->CreateSamplerState(&ss,(aux?g.auxSample:emissive?g.esample:g.sample).GetAddressOf()),"sampler");
                (aux?g.aux:emissive?g.em:g.base)=view;
                UINT &coord=aux?g.args.auxCoord:emissive?g.args.ecoord:g.args.texcoord;
                UINT &enable=aux?g.args.enableAux:emissive?g.args.enableEm:g.args.enableTex;
                coord=UINT(map.uv);enable=1;
                float* a=aux?g.args.auxA:emissive?g.args.emA:g.args.uvA;
                float* b=aux?g.args.auxB:emissive?g.args.emB:g.args.uvB;
                std::copy_n(map.uvAffine.begin(),3,a);std::copy_n(map.uvAffine.begin()+3,3,b);
            }
#ifdef HD005_MATERIAL_MOTION_PROBE
            if(uvPilot&&uvPilot->targets(it.material)) {
                if(!g.args.enableTex)throw std::runtime_error("UV pilot material lacks its proven base map");
                g.motionMaterial=it.material;
                g.baseOffsets={g.args.uvA[2],g.args.uvB[2]};
            }
#endif
#ifdef HD005_COMPOSITION_PROBE
            if(g.args.debugChannel==15&&(g.args.enableTex!=1||!g.args.maps[0].on||!g.args.maps[1].on||!g.args.maps[2].on||!g.args.maps[3].on))
                throw std::runtime_error("Composition lab map missing");
#endif
            draws.emplace_back(std::move(g));
        }
#ifdef HD005_MATERIAL_MOTION_PROBE
        if(uvPilot) for(const auto& track:uvPilot->tracks) {
            if(std::none_of(draws.begin(),draws.end(),[&](const auto& d){return d.motionMaterial==track.slot;}))
                throw std::runtime_error("UV pilot target not drawn");
        }
#endif
        if(updating)definition=std::make_unique<HdScene>(std::move(scene));
    }
    bool UpdatePose(uint64_t delta,uint32_t packet) {
        if(!definition||last<=first)return true;
        const bool fromBattle=(packet&0xFF000000u)==0xD3000000u && std::getenv("PORT_FIDELITY_003_ROLES");
        const auto token=fromBattle?(uint64_t(packet)|0x100000000ull):delta;
        if(previousTick==token)return true;
        const auto role=(packet>>16)&7;
        size_t idx=clipIndex;
        float t=first+float(std::fmod(double(delta)/60.0,last-first));
        if(fromBattle) {
#ifdef HD004_EXPLICIT_ROLE_CONTRACT
            const auto v=roleContract?roleContract->Resolve(static_cast<roles::Event>(role),packet&65535u):std::nullopt;
            if(!v)return false;
            idx=v->clip;t=static_cast<float>(v->seconds);
#else
            if(role>=roleClips.size())throw std::runtime_error("Unknown battle pose role");
            idx=roleClips[role];
            const auto [a0,b0]=clipBounds.at(idx);
            t=a0+(b0-a0)*float(packet&65535u)/65535.0f;
#endif
        }
        const auto& a=definition->source;
        const auto f=anim::Pose(a,sceneIndex,idx,t);
        for(auto& d:draws)if(d.skin) {
            using namespace fastgltf::math;
            const auto v=anim::Palette(a,f,d.skinNode);
            const auto& node=f.transform.at(d.skinNode);
            for(size_t j=0;j<v.size();++j) {
                const auto m=node*v[j];
                if(std::fabs(determinant(m))<1.e-12f)throw std::runtime_error("Singular animated joint");
                d.skin->joints[j]=m;d.skin->jointNormals[j]=transpose(inverse(m));
            }
        }
#ifdef HD005_MATERIAL_MOTION_PROBE
        if(uvPilot)for(auto& d:draws)if(d.motionMaterial!=SIZE_MAX) {
            const auto v=uvPilot->offsets(d.motionMaterial,t,d.baseOffsets[0],d.baseOffsets[1]);
            if(!std::isfinite(v[0])||!std::isfinite(v[1]))throw std::runtime_error("UV pilot invalid sample");
            d.args.uvA[2]=v[0];d.args.uvB[2]=v[1];
            if(std::getenv("PORT_HD_UV_PROBE_TRACE"))
                std::fprintf(stderr,"[hd005-uv] elapsed=%llu clip=%zu mat=%zu t=%.9g u=%.9g v=%.9g\n",
                  (unsigned long long)delta,idx,d.motionMaterial,t,v[0],v[1]);
        }
#endif
        previousTick=token;
        return true;
    }
    bool Draw(ID3D11DeviceContext* c,const float* mp,uint32_t dex,uint64_t tick,[[maybe_unused]] uint32_t packet) {
        ComPtr<ID3D11RenderTargetView> color;
        ComPtr<ID3D11DepthStencilView> depth;
        c->OMGetRenderTargets(1,color.GetAddressOf(),depth.GetAddressOf());
        if(!color || !depth)return false;
#ifdef HD005_GAS_DEPTH_OBSERVE
#ifdef HD005_FIRE_DEPTH_OBSERVE
        const bool observedSpecies=dex==126;
#else
        const bool observedSpecies=dex==109||dex==110;
#endif
        if(observedSpecies&&std::getenv("PORT_HD_SMOKE_DEPTH_TRACE")&&
           (lastObservedDsv.Get()!=depth.Get()||lastObservedRtv.Get()!=color.Get())) {
            stadium_hd::gas_host::DepthOwnerStamp stamp{};
            const bool owned=stadium_hd::gas_host::ReadDepthOwner(depth.Get(),stamp);
            D3D11_DEPTH_STENCIL_VIEW_DESC ds{};depth->GetDesc(&ds);
            std::fprintf(stderr,"[gas-depth-actor] dex=%u vi=%llu dsv=%p color=%p owned=%u fb=%u epoch=%llu dsv_format=%u\n",
                dex,static_cast<unsigned long long>(tick),static_cast<void*>(depth.Get()),
                static_cast<void*>(color.Get()),unsigned(owned),stamp.framebufferId,
                static_cast<unsigned long long>(stamp.epoch),unsigned(ds.Format));
            lastObservedDsv=depth;
            lastObservedRtv=color;
        }
#endif
        D3D11_RENDER_TARGET_VIEW_DESC target{};color->GetDesc(&target);
        const bool encode=target.Format!=DXGI_FORMAT_R8G8B8A8_UNORM_SRGB&&target.Format!=DXGI_FORMAT_B8G8R8A8_UNORM_SRGB;
#ifdef HD005_COMPOSITION_PROBE
        if(!composition.empty()&&!colorTransferLogged) {
            for(const auto& pp:draws) if(pp.args.debugChannel==15) {
                D3D11_SHADER_RESOURCE_VIEW_DESC baseView{},normalView{},aoView{};
                pp.base->GetDesc(&baseView);
                pp.pbrView.at(1)->GetDesc(&normalView);pp.pbrView.at(2)->GetDesc(&aoView);
                std::fprintf(stderr,"[comp-transfer] dex=%u vi=%llu rtv=%u base_srv=%u normal_srv=%u ao_srv=%u manual_encode=%u chart=%u\n",
                  dex,(unsigned long long)tick,unsigned(target.Format),unsigned(baseView.Format),
                  unsigned(normalView.Format),unsigned(aoView.Format),unsigned(encode),pp.args.auxPad0);
                colorTransferLogged=true;
                break;
            }
        }
#endif
        ScopedPipelineDX11 restore(*c);
        struct ScopeB1 {ID3D11DeviceContext* ctx;ComPtr<ID3D11Buffer> prior;
            ~ScopeB1(){ctx->VSSetConstantBuffers(1,1,prior.GetAddressOf());}} restoreSkin{c,{}};
        c->VSGetConstantBuffers(1,1,restoreSkin.prior.GetAddressOf());c->VSSetConstantBuffers(1,1,skinConstants.GetAddressOf());
        static const SkinCB off{};
        c->IASetInputLayout(layout.Get());c->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
        c->VSSetShader(vs.Get(),nullptr,0);c->PSSetShader(ps.Get(),nullptr,0);
#ifdef HD004_SAMPLE_TAP
        if(std::getenv("PORT_FIDELITY_004_CENTROID")){
            // Cache per device/pass, never shared across devices.
            if(!centroidPs) {
                auto p=Shader("PS_Centroid","ps_5_0");
                Check(owner->CreatePixelShader(p->GetBufferPointer(),p->GetBufferSize(),nullptr,centroidPs.GetAddressOf()),"centroid shader");
            }
            c->PSSetShader(centroidPs.Get(),nullptr,0);
        }
#endif
        c->VSSetConstantBuffers(0,1,constants.GetAddressOf());c->PSSetConstantBuffers(0,1,constants.GetAddressOf());
#ifdef HD004_SAMPLE_TAP
        std::unique_ptr<SampleTap> tap;
        if(dex==40 && tick>=3084 && tick<=3094 && std::getenv("PORT_FIDELITY_004_SAMPLE_TAP")) {
            tap=std::make_unique<SampleTap>(owner.Get(),color.Get());
            tap->bind(c,color.Get(),depth.Get());
        }
#endif
        std::vector<Primitive*> transparent;
#ifdef HD005_SCENE_LIGHT_CALIBRATION
        const bool atSample=replayLight&&replayLight->matches(dex,tick,packet,mp);
        if(atSample)std::fprintf(stderr,"[hd005-light-replay] dex=%u vi=%llu transfer=%u packet=%u\n",
            dex,static_cast<unsigned long long>(tick),replayLight->hypothesis,packet);
#endif
        const auto draw=[&](Primitive& p) {
            std::memcpy(p.args.mp,mp,16*sizeof(float));p.args.encode=encode?1:0;
            using namespace fastgltf::math;
            const fmat3x3 rays(fvec3(mp[0],mp[1],mp[3]),fvec3(mp[4],mp[5],mp[7]),fvec3(mp[8],mp[9],mp[11]));
            const fvec3 eye=std::fabs(determinant(rays))>1.e-10f?inverse(rays)*fvec3(-mp[12],-mp[13],-mp[15]):fvec3(0,512,3500);
            for(unsigned i=0;i<3;i++)p.args.eye[i]=eye[i];
#ifdef HD005_SCENE_LIGHT_CALIBRATION
            p.args.ambientHypothesis[3]=0; // reset per draw, never let one actor or camera inherit.
            if(atSample&&p.args.debugChannel==15&&p.args.auxPad0==0) {
                const auto& rig=replayLight->coefficients;
                const auto write_direction=[](float* dst,scene_lighting::Vec3 d) {
                    dst[0]=d.x;dst[1]=d.y;dst[2]=d.z;
                };
                write_direction(p.args.lightA,rig.toward_light_actor[0]);
                write_direction(p.args.lightB,rig.toward_light_actor[1]);
                const auto convert=[&](float* dst,const auto& rgb) {
                    for(unsigned k=0;k<3;++k) {
                        const float q=rgb[k]/255.f;
                        dst[k]=replayLight->hypothesis==1?q:(q<=.04045f?q/12.92f:std::pow((q+.055f)/1.055f,2.4f));
                    }
                };
                convert(p.args.energyA,rig.directional_code[0]);convert(p.args.energyB,rig.directional_code[1]);
                convert(p.args.ambientHypothesis,rig.ambient_code);
                p.args.ambientHypothesis[3]=float(replayLight->hypothesis);
            }
#endif
            c->UpdateSubresource(constants.Get(),0,nullptr,&p.args,0,0);
            c->UpdateSubresource(skinConstants.Get(),0,nullptr,p.skin?p.skin.get():&off,0,0);
            constexpr UINT stride=sizeof(V),offset=0;
            c->IASetVertexBuffers(0,1,p.vb.GetAddressOf(),&stride,&offset);
            c->OMSetBlendState(p.blend.Get(),nullptr,0xFFFFFFFFu);c->OMSetDepthStencilState(p.depth.Get(),0);
            c->RSSetState(p.raster.Get());
            ID3D11ShaderResourceView* tex[8]={p.base.Get(),p.em.Get(),p.aux.Get()};
            ID3D11SamplerState* sam[8]={p.sample.Get(),p.esample.Get(),p.auxSample.Get()};
            if(p.args.debugChannel==7||p.args.debugChannel==15)for(unsigned i=0;i<6;i++){tex[i+2]=p.pbrView[i].Get();sam[i+2]=p.pbrSampler[i].Get();}
            c->PSSetShaderResources(0,8,tex);c->PSSetSamplers(0,8,sam);
            if(p.ib){c->IASetIndexBuffer(p.ib.Get(),DXGI_FORMAT_R32_UINT,0);c->DrawIndexed(p.count,0,0);}
            else c->Draw(p.count,0);
        };
        // Preflight allocations and depth sorting before submitting any draw.
        transparent.reserve(draws.size());
        for(auto& p:draws)if(p.args.mode==2)transparent.push_back(&p);
        const auto clipZ=[&](const Primitive* p) {
            const auto& x=p->center;
            const float z=x[0]*mp[2]+x[1]*mp[6]+x[2]*mp[10]+mp[14];
            const float w=x[0]*mp[3]+x[1]*mp[7]+x[2]*mp[11]+mp[15];
            return z/(std::fabs(w)>.0001f?w:1.f);
        };
        std::stable_sort(transparent.begin(),transparent.end(),[&](const auto* a,const auto* b){return clipZ(a)>clipZ(b);});
#ifdef HD005_FIRE_BATTLE_PROBE
        using namespace native_fire;
        std::unique_ptr<FireViewportDx11> fireView;
        const FireViewportKey fireKey{tick,reinterpret_cast<uintptr_t>(color.Get()),
                                      reinterpret_cast<uintptr_t>(this),1};
        FireBattleProbe::Layers fireLayers{};
        std::array<float,3> fireEye{};
        if(fireCarrier&&tick>=1130&&tick<=1430)try {
            using namespace fastgltf::math;
            const fmat3x3 rays(fvec3(mp[0],mp[1],mp[3]),fvec3(mp[4],mp[5],mp[7]),fvec3(mp[8],mp[9],mp[11]));
            if(!std::isfinite(determinant(rays))||std::fabs(determinant(rays))<=1.e-10f)
                throw std::runtime_error("unqualified fire camera matrix");
            const auto eye=inverse(rays)*fvec3(-mp[12],-mp[13],-mp[15]);
            for(unsigned k=0;k<3;++k)fireEye[k]=eye[k];
            if(!std::all_of(fireEye.begin(),fireEye.end(),[](float v){return std::isfinite(v);}))
                throw std::runtime_error("nonfinite fire camera");
            for(const auto& p:draws)if(p.fireLayer) {
                auto& slot=fireLayers.at(p.fireLayer-1);
                if(slot.pose||!p.skin||!p.skin->on)throw std::runtime_error("ambiguous Magmar layer");
                static_assert(sizeof(p.skin->joints[0])==sizeof(float)*16);
                slot={reinterpret_cast<const float*>(p.skin->joints.data()),
                      reinterpret_cast<const float*>(p.skin->jointNormals.data()),p.skin->fit};
            }
            for(const auto& l:fireLayers)if(!l.pose)throw std::runtime_error("missing Magmar fire geometry");
            D3D11_DEPTH_STENCIL_VIEW_DESC z{};depth->GetDesc(&z);
            if(z.Format!=DXGI_FORMAT_D32_FLOAT)throw std::runtime_error("wrong Magmar scene DSV");
            if(!fire)fire=std::make_unique<FireBattleProbe>(*owner.Get(),
                std::filesystem::path(std::getenv("PORT_HD_MAGMAR_FIRE_PROBE")),fireCode);
            // The body may bind t7 during the opaque draws below. Its own
            // SRV is explicitly unbound before the private target is reused.
            ID3D11ShaderResourceView* empty=nullptr;c->PSSetShaderResources(7,1,&empty);
            fireView=std::make_unique<FireViewportDx11>(c,fireKey,true,true,4);
        } catch(const std::exception& e) {
            if(!fireWarned)std::fprintf(stderr,"[magmar-probe] preflight skipped: %s\n",e.what());
            fireWarned=true;
        }
        for(auto& p:draws)if(p.args.mode!=2&&!(fireView&&p.fireLayer))draw(p);
        if(fireView){
            fire->Draw(*c,*fireView,fireKey,fireLayers,mp,fireEye.data());
            std::fprintf(stderr,"[magmar-probe] drew vi=%llu layers=4 static_uv=1\n",static_cast<unsigned long long>(tick));
        }
#else
        for(auto& p:draws)if(p.args.mode!=2)draw(p);
#endif
        for(auto* p:transparent)draw(*p);
#ifdef HD004_SAMPLE_TAP
        if(tap)tap->read(c,color.Get(),depth.Get(),tick);
#endif
        return true;
    }
};
}
extern "C" __declspec(dllexport) BOOL PortDrawStadiumHD003Roles(ID3D11Device* dev,ID3D11DeviceContext* ctx,const float* mp,uint32_t dex,uint64_t tick,uint32_t packet) noexcept {
    struct Slot {std::unique_ptr<Pass> pass;uint64_t begin=0;bool failed=false, reported=false;unsigned samples=0;};
    static std::unordered_map<uint32_t,Slot> slots;
    char name[64];
    std::snprintf(name,sizeof(name),"PORT_FIDELITY_003_GLTF_%03u",dex);
    const char* file=std::getenv(name);
    if(!file && std::getenv("PORT_LAB_HD"))file=std::getenv("PORT_FIDELITY_003_GLTF");
    if(!file||!dev||!ctx||!mp)return FALSE;
    Slot* attempted=nullptr;
    try {
        auto& p=slots[dex];
        attempted=&p;
        if(p.failed)return FALSE;
        if(!p.pass||p.pass->owner.Get()!=dev){p.pass=std::make_unique<Pass>(dev,std::filesystem::path(file),dex);p.begin=tick;}
        if(!p.reported && std::getenv("PORT_FIDELITY_004_ADAPTER_TRACE")){
            Microsoft::WRL::ComPtr<IDXGIDevice> dxgi;
            Microsoft::WRL::ComPtr<IDXGIAdapter> adapter;
            DXGI_ADAPTER_DESC desc{};
            if(SUCCEEDED(dev->QueryInterface(IID_PPV_ARGS(dxgi.GetAddressOf()))) &&
               SUCCEEDED(dxgi->GetAdapter(adapter.GetAddressOf())) && SUCCEEDED(adapter->GetDesc(&desc)))
                std::fprintf(stderr,"[fid004-adapter] dex=%u vendor=%04X device=%04X dedicated_bytes=%llu name=%ls\n",
                             dex,desc.VendorId,desc.DeviceId,
                             static_cast<unsigned long long>(desc.DedicatedVideoMemory),desc.Description);
            else std::fprintf(stderr,"[fid004-adapter] descriptor unavailable\n");
        }
        auto& next=*p.pass;
        const auto elapsed=tick>=p.begin?tick-p.begin:0;
        if(!next.UpdatePose(elapsed,packet)){
            std::fprintf(stderr,"[fid004-rolemap] fallback dex=%u: unmapped event %u\n",dex,(packet>>16)&7);
            return FALSE;
        }
        const auto ok=next.Draw(ctx,mp,dex,tick,packet);
        if(ok&&!p.reported){
            std::fprintf(stderr,"[fid003-native] GLTF draw=%zu unsupported_material_maps=%zu shared_depth=1\n",next.draws.size(),next.unsupported);
            std::fprintf(stderr,"[fid003-native] debug_bindings=%zu stock_origin=%g,%g,%g stock_scale=%.9g matrix=",next.debugMapBindings,next.origin[0],next.origin[1],next.origin[2],next.unitScale);
            for(size_t i=0;i<16;++i)std::fprintf(stderr," %.9g",mp[i]);
            std::fprintf(stderr,"\n");p.reported=true;
        }
        if(ok && (packet&0xFF000000u)==0xD3000000u && std::getenv("PORT_FIDELITY_003_ROLES"))
            std::fprintf(stderr,"[fid003-role] dex=%u vi=%llu role=%u fraction=%u\n",dex,(unsigned long long)tick,(packet>>16)&7,packet&65535u);
        return ok?TRUE:FALSE;
    } catch(const std::exception& e){std::fprintf(stderr,"[fid003-native] fallback dex=%u: %s\n",dex,e.what());if(attempted)attempted->failed=true;return FALSE;}
    catch(...){if(attempted)attempted->failed=true;return FALSE;}
}

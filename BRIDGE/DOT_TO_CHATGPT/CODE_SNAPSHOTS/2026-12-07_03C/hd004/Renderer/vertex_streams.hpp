#pragma once
#include "hd_scene.hpp"
#include <cstdint>
#include <limits>
#include <string>

namespace stadium_hd {
struct VertexStreams {
    std::vector<std::array<float,3>> positions;
    std::vector<std::array<float,3>> normals;
    std::vector<std::array<float,4>> tangents;
    std::vector<std::pair<size_t,std::vector<std::array<float,2>>>> uv;
    std::vector<uint32_t> indices;
    fastgltf::ComponentType originalIndexType=fastgltf::ComponentType::UnsignedInt;
    fastgltf::PrimitiveType topology=fastgltf::PrimitiveType::Triangles;
};

template<size_t N, typename V>
std::vector<std::array<float,N>> ReadStream(const fastgltf::Asset& asset,const fastgltf::Accessor& a) {
    std::vector<std::array<float,N>> out;
    out.reserve(a.count);
    fastgltf::iterateAccessor<V>(asset,a,[&](const V& v) {
        std::array<float,N> row{};
        for(size_t j=0;j<N;++j) {
            row[j]=v[j];
            if(!std::isfinite(row[j]))throw std::runtime_error("Non-finite vertex attribute");
        }
        out.push_back(row);
    });
    if (out.size()!=a.count)throw std::runtime_error("Incorrect vertex accessor count");
    return out;
}

inline VertexStreams BuildVertexStreams(const fastgltf::Asset& src,const fastgltf::Primitive& p) {
    VertexStreams out;
    const auto position=p.findAttribute("POSITION");
    if (position==p.attributes.end())throw std::runtime_error("Missing primitive POSITION");
    const auto& pos=src.accessors.at(position->accessorIndex);
    out.positions=ReadStream<3,fastgltf::math::fvec3>(src,pos);
    for(const auto& x:p.attributes) {
        const auto& a=src.accessors.at(x.accessorIndex);
        if(a.count!=pos.count)throw std::runtime_error("Primitive attribute count differs from POSITION");
        if(x.name=="NORMAL")out.normals=ReadStream<3,fastgltf::math::fvec3>(src,a);
        else if(x.name=="TANGENT")out.tangents=ReadStream<4,fastgltf::math::fvec4>(src,a);
        else if(x.name.starts_with("TEXCOORD_")) {
            out.uv.emplace_back(std::stoul(x.name.substr(9)),ReadStream<2,fastgltf::math::fvec2>(src,a));
        }
    }
    out.topology=p.type;
    if(p.indicesAccessor) {
        const auto& ix=src.accessors.at(*p.indicesAccessor);
        out.originalIndexType=ix.componentType;
        out.indices.reserve(ix.count);
        fastgltf::iterateAccessor<uint32_t>(src,ix,[&](uint32_t x){
            if(x>=out.positions.size())throw std::runtime_error("Index outside vertex stream");
            out.indices.push_back(x);
        });
    } // A primitive with no index accessor remains non-indexed.
    return out;
}
}

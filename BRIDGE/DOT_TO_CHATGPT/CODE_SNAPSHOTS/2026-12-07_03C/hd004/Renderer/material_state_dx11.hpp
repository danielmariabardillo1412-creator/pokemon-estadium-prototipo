#pragma once
#include "texture_binding.hpp"
#include <d3d11.h>
#include <cfloat>
#include <stdexcept>

namespace stadium_hd {
inline D3D11_TEXTURE_ADDRESS_MODE Address(int v) {
    switch(v) {
    case 10497:return D3D11_TEXTURE_ADDRESS_WRAP;
    case 33071:return D3D11_TEXTURE_ADDRESS_CLAMP;
    case 33648:return D3D11_TEXTURE_ADDRESS_MIRROR;
    default:throw std::invalid_argument("Unsupported wrap in GLTF");
    }
}
inline D3D11_SAMPLER_DESC SamplerDesc(const TextureBinding& b) {
    const auto pf = D3D11_FILTER_TYPE_POINT, lf = D3D11_FILTER_TYPE_LINEAR;
    const auto mag = b.magFilter==9728 ? pf : lf;
    D3D11_FILTER_TYPE min=lf, mip=lf;
    bool useMip=true;
    switch(b.minFilter) {
    case 0: break; // Explicit implementation default: trilinear.
    case 9728:min=pf;mip=pf;useMip=false;break;
    case 9729:min=lf;mip=pf;useMip=false;break;
    case 9984:min=pf;mip=pf;break;
    case 9985:min=lf;mip=pf;break;
    case 9986:min=pf;mip=lf;break;
    case 9987:break;
    default:throw std::invalid_argument("Unsupported min filter in GLTF");
    }
    D3D11_SAMPLER_DESC r{};
    r.Filter=D3D11_ENCODE_BASIC_FILTER(min,mag,mip,D3D11_FILTER_REDUCTION_TYPE_STANDARD);
    r.AddressU=Address(b.wrapU); r.AddressV=Address(b.wrapV);
    r.AddressW=D3D11_TEXTURE_ADDRESS_CLAMP;
    r.MaxAnisotropy=1; r.ComparisonFunc=D3D11_COMPARISON_NEVER;
    r.MaxLOD=useMip?FLT_MAX:0.0f;
    return r;
}
struct MaterialPass {
    D3D11_BLEND_DESC blend;
    D3D11_DEPTH_STENCIL_DESC depth;
    float alphaCutoff;
    bool clipAlpha;
};
inline MaterialPass MaterialState(fastgltf::AlphaMode mode,float cutoff) {
    MaterialPass state{};
    const auto isBlend=mode==fastgltf::AlphaMode::Blend;
    state.clipAlpha=mode==fastgltf::AlphaMode::Mask;
    state.alphaCutoff=cutoff;
    auto& r=state.blend.RenderTarget[0];
    r.BlendEnable=isBlend;
    r.SrcBlend=D3D11_BLEND_SRC_ALPHA; r.DestBlend=D3D11_BLEND_INV_SRC_ALPHA;
    r.BlendOp=D3D11_BLEND_OP_ADD;
    r.SrcBlendAlpha=D3D11_BLEND_ONE; r.DestBlendAlpha=D3D11_BLEND_INV_SRC_ALPHA;
    r.BlendOpAlpha=D3D11_BLEND_OP_ADD; r.RenderTargetWriteMask=D3D11_COLOR_WRITE_ENABLE_ALL;
    state.depth.DepthEnable=true;
    state.depth.DepthWriteMask=isBlend?D3D11_DEPTH_WRITE_MASK_ZERO:D3D11_DEPTH_WRITE_MASK_ALL;
    state.depth.DepthFunc=D3D11_COMPARISON_LESS_EQUAL;
    return state;
}
}

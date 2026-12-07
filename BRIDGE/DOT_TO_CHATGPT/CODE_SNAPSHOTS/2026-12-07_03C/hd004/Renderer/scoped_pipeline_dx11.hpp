#pragma once
#include <d3d11.h>
#include <wrl/client.h>
#include <array>

namespace stadium_hd {
using Microsoft::WRL::ComPtr;
// Scope for the native material pass: slot 0 for vertex input and each stage CB,
// PS resource/sampler slots 0..7. The pass must not change targets, viewport or scissor.
class ScopedPipelineDX11 {
    static constexpr unsigned Slots=8;
    ID3D11DeviceContext& ctx;
    ComPtr<ID3D11InputLayout> layout;
    ComPtr<ID3D11Buffer> vb,ib,vsCB,psCB;
    ComPtr<ID3D11VertexShader> vs;
    ComPtr<ID3D11PixelShader> ps;
    ComPtr<ID3D11BlendState> blend;
    ComPtr<ID3D11DepthStencilState> depth;
    ComPtr<ID3D11RasterizerState> raster;
    std::array<ID3D11ShaderResourceView*,Slots> textures{};
    std::array<ID3D11SamplerState*,Slots> samplers{};
    std::array<ID3D11ClassInstance*,D3D11_SHADER_MAX_INTERFACES> vsClasses{},psClasses{};
    UINT vsClassCount=UINT(vsClasses.size()),psClassCount=UINT(psClasses.size());
    UINT stride=0,voff=0,ioff=0,mask=0,stencil=0;
    DXGI_FORMAT idx=DXGI_FORMAT_UNKNOWN;
    D3D11_PRIMITIVE_TOPOLOGY topology=D3D11_PRIMITIVE_TOPOLOGY_UNDEFINED;
    FLOAT factor[4]{};
public:
    explicit ScopedPipelineDX11(ID3D11DeviceContext& c):ctx(c) {
        ctx.IAGetInputLayout(layout.GetAddressOf()); ctx.IAGetPrimitiveTopology(&topology);
        ctx.IAGetVertexBuffers(0,1,vb.GetAddressOf(),&stride,&voff);
        ctx.IAGetIndexBuffer(ib.GetAddressOf(),&idx,&ioff);
        ctx.VSGetShader(vs.GetAddressOf(),vsClasses.data(),&vsClassCount);
        ctx.PSGetShader(ps.GetAddressOf(),psClasses.data(),&psClassCount);
        ctx.VSGetConstantBuffers(0,1,vsCB.GetAddressOf());
        ctx.PSGetConstantBuffers(0,1,psCB.GetAddressOf());
        ctx.PSGetShaderResources(0,Slots,textures.data());ctx.PSGetSamplers(0,Slots,samplers.data());
        ctx.OMGetBlendState(blend.GetAddressOf(),factor,&mask);
        ctx.OMGetDepthStencilState(depth.GetAddressOf(),&stencil);
        ctx.RSGetState(raster.GetAddressOf());
    }
    ScopedPipelineDX11(const ScopedPipelineDX11&)=delete;
    ScopedPipelineDX11& operator=(const ScopedPipelineDX11&)=delete;
    ~ScopedPipelineDX11() {
        ctx.RSSetState(raster.Get());
        ctx.OMSetDepthStencilState(depth.Get(),stencil);
        ctx.OMSetBlendState(blend.Get(),factor,mask);
        ctx.PSSetShaderResources(0,Slots,textures.data());ctx.PSSetSamplers(0,Slots,samplers.data());
        ctx.VSSetConstantBuffers(0,1,vsCB.GetAddressOf());
        ctx.PSSetConstantBuffers(0,1,psCB.GetAddressOf());
        ctx.VSSetShader(vs.Get(),vsClasses.data(),vsClassCount);
        ctx.PSSetShader(ps.Get(),psClasses.data(),psClassCount);
        ctx.IASetIndexBuffer(ib.Get(),idx,ioff);
        ctx.IASetVertexBuffers(0,1,vb.GetAddressOf(),&stride,&voff);
        ctx.IASetPrimitiveTopology(topology);ctx.IASetInputLayout(layout.Get());
        const auto release=[](const auto& a){for(auto* p:a)if(p)p->Release();};
        release(textures);release(samplers);release(vsClasses);release(psClasses);
    }
};
}

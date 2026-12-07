#pragma once
#include <d3d11.h>
#include <d3dcompiler.h>
#include <wrl/client.h>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <stdexcept>
#include <vector>
#include <cstring>

namespace qa4 {
using Microsoft::WRL::ComPtr;
inline void check(HRESULT h,const char* msg){if(FAILED(h))throw std::runtime_error(msg);}
inline ComPtr<ID3DBlob> compile(const char* code,const char* name,const char* target) {
    ComPtr<ID3DBlob> result,errors;
    const auto hr=D3DCompile(code,std::strlen(code),nullptr,nullptr,nullptr,name,target,0,0,&result,&errors);
    if(FAILED(hr)&&errors)throw std::runtime_error(static_cast<const char*>(errors->GetBufferPointer()));
    check(hr,"D3DCompile");return result;
}
struct Record {uint32_t rgba; float depth; float x; float y;};
static_assert(sizeof(Record)==16);
class Reader {
    ComPtr<ID3D11ComputeShader> cs;
    ID3D11Device* d;
    ID3D11DeviceContext* c;
public:
    Reader(ID3D11Device* dev,ID3D11DeviceContext* ctx):d(dev),c(ctx) {
        auto sh=compile(R"(
Texture2DMS<float4,4> inp:register(t0);
Texture2DMS<float,4> dep:register(t1);
struct Row {uint rgba; float depth; float2 position;};
RWStructuredBuffer<Row> output:register(u0);
[numthreads(8,8,1)]
void Main(uint3 pos:SV_DispatchThreadID) {
    uint w,h,n;inp.GetDimensions(w,h,n);
    if(pos.x>=w||pos.y>=h||pos.z>=4)return;
    uint4 b=(uint4)round(saturate(inp.Load(pos.xy,pos.z))*255.0);
    Row r;
    r.rgba=b.x|(b.y<<8)|(b.z<<16)|(b.w<<24);
    r.depth=dep.Load(pos.xy,pos.z);
    r.position=inp.GetSamplePosition(pos.z);
    output[(pos.y*w+pos.x)*4+pos.z]=r;
}
)", "Main","cs_5_0");
        check(d->CreateComputeShader(sh->GetBufferPointer(),sh->GetBufferSize(),nullptr,&cs),"create readback CS");
    }
    std::vector<Record> fetch(ID3D11Texture2D* color,ID3D11Texture2D* depth) const {
        D3D11_TEXTURE2D_DESC t{},z{};color->GetDesc(&t);depth->GetDesc(&z);
        if(t.SampleDesc.Count!=4||z.SampleDesc.Count!=4||t.Width!=z.Width||t.Height!=z.Height||
           t.Format!=DXGI_FORMAT_R8G8B8A8_UNORM||z.Format!=DXGI_FORMAT_R32G8X24_TYPELESS||
           t.Width>1920||t.Height>1080)throw std::runtime_error("readback format mismatch");
        D3D11_SHADER_RESOURCE_VIEW_DESC view{};view.ViewDimension=D3D11_SRV_DIMENSION_TEXTURE2DMS;
        view.Format=t.Format;ComPtr<ID3D11ShaderResourceView> rc,rz;
        check(d->CreateShaderResourceView(color,&view,&rc),"coverage SRV");
        view.Format=DXGI_FORMAT_R32_FLOAT_X8X24_TYPELESS;
        check(d->CreateShaderResourceView(depth,&view,&rz),"depth SRV");
        const auto count=static_cast<size_t>(t.Width)*t.Height*4;
        D3D11_BUFFER_DESC b{};b.ByteWidth=UINT(sizeof(Record)*count);b.Usage=D3D11_USAGE_DEFAULT;
        b.BindFlags=D3D11_BIND_UNORDERED_ACCESS;b.MiscFlags=D3D11_RESOURCE_MISC_BUFFER_STRUCTURED;b.StructureByteStride=sizeof(Record);
        ComPtr<ID3D11Buffer> output,stage;check(d->CreateBuffer(&b,nullptr,&output),"structured output");
        D3D11_UNORDERED_ACCESS_VIEW_DESC u{};u.ViewDimension=D3D11_UAV_DIMENSION_BUFFER;
        u.Format=DXGI_FORMAT_UNKNOWN;u.Buffer.NumElements=UINT(count);
        ComPtr<ID3D11UnorderedAccessView> out;check(d->CreateUnorderedAccessView(output.Get(),&u,&out),"readback UAV");
        b.Usage=D3D11_USAGE_STAGING;b.BindFlags=0;b.MiscFlags=0;b.CPUAccessFlags=D3D11_CPU_ACCESS_READ;b.StructureByteStride=0;
        check(d->CreateBuffer(&b,nullptr,&stage),"readback staging");
        c->OMSetRenderTargets(0,nullptr,nullptr);
        ID3D11ShaderResourceView* srv[]={rc.Get(),rz.Get()};
        c->CSSetShader(cs.Get(),nullptr,0);c->CSSetShaderResources(0,2,srv);c->CSSetUnorderedAccessViews(0,1,out.GetAddressOf(),nullptr);
        c->Dispatch((t.Width+7)/8,(t.Height+7)/8,4);
        ID3D11ShaderResourceView* none[]={nullptr,nullptr};ID3D11UnorderedAccessView* no=nullptr;
        c->CSSetShaderResources(0,2,none);c->CSSetUnorderedAccessViews(0,1,&no,nullptr);c->CSSetShader(nullptr,nullptr,0);
        c->CopyResource(stage.Get(),output.Get());
        std::vector<Record> result(count);
        D3D11_MAPPED_SUBRESOURCE mapped{};check(c->Map(stage.Get(),0,D3D11_MAP_READ,0,&mapped),"readback Map");
        std::memcpy(result.data(),mapped.pData,b.ByteWidth);c->Unmap(stage.Get(),0);return result;
    }
};
}

// Compare sRGB hardware interpolation, encoded interpolation + shader EOTF, and linear data.
#include "msaa_readback_0004.hpp"
#include <cstdio>
using namespace qa4;
const char* hlsl=R"(
Texture2D<float4> tex:register(t0);
SamplerState wrapU:register(s0);
SamplerState clampU:register(s1);
float4 V(uint i:SV_VertexID):SV_Position {
    float2 p[3]={float2(-1,-1),float2(-1,3),float2(3,-1)};
    return float4(p[i],0.5,1);
}
float4 P(float4 at:SV_Position):SV_Target {
    const float u[5]={.25,.5,.75,0,1.125};
    const uint x=uint(at.x);
    return x<4?tex.SampleLevel(wrapU,float2(u[x],.5),0):tex.SampleLevel(clampU,float2(u[x],.5),0);
}
float4 Decode(float4 at:SV_Position):SV_Target {
    float4 v=P(at);
    float3 f=lerp(v.rgb/12.92,pow((v.rgb+.055)/1.055,2.4),step(.04045,v.rgb));
    return float4(f,v.a);
}
)";
int main(){
 try{
    ComPtr<ID3D11Device>d;ComPtr<ID3D11DeviceContext>c;
    check(D3D11CreateDevice(nullptr,D3D_DRIVER_TYPE_HARDWARE,nullptr,0,nullptr,0,D3D11_SDK_VERSION,&d,nullptr,&c),"device");
    auto vb=compile(hlsl,"V","vs_5_0"), pb=compile(hlsl,"P","ps_5_0"),db=compile(hlsl,"Decode","ps_5_0");
    ComPtr<ID3D11VertexShader> vs;ComPtr<ID3D11PixelShader> ps,pe;
    check(d->CreateVertexShader(vb->GetBufferPointer(),vb->GetBufferSize(),nullptr,&vs),"VS");
    check(d->CreatePixelShader(pb->GetBufferPointer(),pb->GetBufferSize(),nullptr,&ps),"PS");
    check(d->CreatePixelShader(db->GetBufferPointer(),db->GetBufferSize(),nullptr,&pe),"decode PS");
    const unsigned char values[]={16,64,200,40,230,128,100,200};
    D3D11_SUBRESOURCE_DATA bytes{values,8,8};
    D3D11_TEXTURE2D_DESC t{};t.Width=5;t.Height=t.MipLevels=t.ArraySize=1;t.Format=DXGI_FORMAT_R32G32B32A32_FLOAT;t.SampleDesc.Count=1;t.BindFlags=D3D11_BIND_RENDER_TARGET;
    ComPtr<ID3D11Texture2D> dst,stage;
    check(d->CreateTexture2D(&t,nullptr,&dst),"float capture");t.BindFlags=0;t.Usage=D3D11_USAGE_STAGING;t.CPUAccessFlags=D3D11_CPU_ACCESS_READ;
    check(d->CreateTexture2D(&t,nullptr,&stage),"stage");
    ComPtr<ID3D11RenderTargetView> rt;check(d->CreateRenderTargetView(dst.Get(),nullptr,&rt),"RTV");
    D3D11_SAMPLER_DESC ss{};ss.Filter=D3D11_FILTER_MIN_MAG_LINEAR_MIP_POINT;
    ss.AddressU=ss.AddressV=ss.AddressW=D3D11_TEXTURE_ADDRESS_WRAP;ss.ComparisonFunc=D3D11_COMPARISON_NEVER;
    ComPtr<ID3D11SamplerState>s0,s1;
    check(d->CreateSamplerState(&ss,&s0),"wrap sampler");ss.AddressU=D3D11_TEXTURE_ADDRESS_CLAMP;
    check(d->CreateSamplerState(&ss,&s1),"clamp sampler");ID3D11SamplerState* stages[]={s0.Get(),s1.Get()};
    c->PSSetSamplers(0,2,stages);c->VSSetShader(vs.Get(),nullptr,0);
    c->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
    D3D11_VIEWPORT vp{0,0,5,1,0,1};c->RSSetViewports(1,&vp);
    std::printf("{\"source\":[16,64,200,40,230,128,100,200],\"rtv\":2,\"uv\":[0.25,0.5,0.75,0,1.125],\"routes\":[");
    for(unsigned n=0;n<3;n++){
        D3D11_TEXTURE2D_DESC src{};src.Width=2;src.Height=src.ArraySize=src.MipLevels=1;src.SampleDesc.Count=1;
        src.Format=n==0?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;src.BindFlags=D3D11_BIND_SHADER_RESOURCE;
        ComPtr<ID3D11Texture2D>im;ComPtr<ID3D11ShaderResourceView>view;
        check(d->CreateTexture2D(&src,&bytes,&im),"fixture texture");
        check(d->CreateShaderResourceView(im.Get(),nullptr,&view),"fixture SRV");
        c->PSSetShader(n==1?pe.Get():ps.Get(),nullptr,0);c->PSSetShaderResources(0,1,view.GetAddressOf());
        c->OMSetRenderTargets(1,rt.GetAddressOf(),nullptr);c->Draw(3,0);c->OMSetRenderTargets(0,nullptr,nullptr);
        c->CopyResource(stage.Get(),dst.Get());D3D11_MAPPED_SUBRESOURCE map{};check(c->Map(stage.Get(),0,D3D11_MAP_READ,0,&map),"fixture read");
        const auto p=static_cast<const float*>(map.pData);
        D3D11_SHADER_RESOURCE_VIEW_DESC actual{};view->GetDesc(&actual);
        std::printf("%s{\"srv\":%u,\"samples\":[",n?",":"",actual.Format);
        for(unsigned j=0;j<5;j++)std::printf("%s[%.9g,%.9g,%.9g,%.9g]",j?",":"",p[4*j],p[4*j+1],p[4*j+2],p[4*j+3]);
        std::printf("]}");c->Unmap(stage.Get(),0);
    }
    std::puts("]}");return 0;
 } catch(const std::exception& e){std::fprintf(stderr,"%s\n",e.what());return 1;}
}

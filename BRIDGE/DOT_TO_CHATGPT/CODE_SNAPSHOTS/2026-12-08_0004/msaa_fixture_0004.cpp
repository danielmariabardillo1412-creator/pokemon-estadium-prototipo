// Standalone synthetic 4x sample-position, per-sample load and resolve fixture.
#include "msaa_readback_0004.hpp"
#include <dxgi.h>
#include <cstdio>
#include <iostream>
using namespace qa4;
constexpr UINT W=1024,H=5;
const char* hlsl=R"(
cbuffer Run:register(b0){float edgeLimit;uint orient;uint a;uint b;}
float4 Full(uint i:SV_VertexID):SV_Position {
    float2 p[3]={float2(-1,-1),float2(-1,3),float2(3,-1)};
    return float4(p[i],0.5,1);
}
float4 Edge(uint i:SV_VertexID):SV_Position{
    float2 p[3]={float2(-2,-2),float2(edgeLimit,-2),float2(edgeLimit,4)};
    float2 q[3]={float2(-2,-2),float2(edgeLimit+2,-2),float2(-2,edgeLimit+2)};
    float2 v=orient==2?q[i]:orient==1?p[i].yx:p[i];
    return float4(2*v.x-1,1-2*v.y,0.25,1);
}
float4 Solid():SV_Target{return float4(1,1,1,1);}
uint packpart(uint sum,uint s){return uint(clamp(int(sum)-int(255*s),0,255));}
float4 Swatch(float4 p:SV_Position,uint s:SV_SampleIndex,out uint cover:SV_Coverage):SV_Target {
    const uint x=uint(p.x), y=uint(p.y);
    cover=15u;
    if(y==1){cover=(1u<<(x%5))-1u; return float4(1,1,1,1);}
    if(y==2)return float4(packpart(x,s),packpart(1020-min(x,1020),s),packpart(x,(s+1)%4),packpart(x,(s+2)%4))/255.0;
    uint v=(x*747796405u+(s+1)*2891336453u+y*1013904223u);v^=v>>11;v*=1597334677u;
    return float4(v&255,(v>>8)&255,(v>>16)&255,v>>24)/255.0;
}
)";
int main(int argc,char** argv){
    try{
        if(argc!=2)throw std::runtime_error("expected output path");
        ComPtr<ID3D11Device>d;ComPtr<ID3D11DeviceContext>c;D3D_FEATURE_LEVEL fl{};
        check(D3D11CreateDevice(nullptr,D3D_DRIVER_TYPE_HARDWARE,nullptr,0,nullptr,0,D3D11_SDK_VERSION,&d,&fl,&c),"device");
        ComPtr<IDXGIDevice> dx;ComPtr<IDXGIAdapter> adapter;DXGI_ADAPTER_DESC ad{};
        check(d.As(&dx),"DXGI device");check(dx->GetAdapter(&adapter),"adapter");check(adapter->GetDesc(&ad),"adapter desc");
        UINT cq=0,dq=0,cs=0,ds=0;
        check(d->CheckMultisampleQualityLevels(DXGI_FORMAT_R8G8B8A8_UNORM,4,&cq),"color quality");
        check(d->CheckMultisampleQualityLevels(DXGI_FORMAT_D32_FLOAT_S8X24_UINT,4,&dq),"depth quality");
        check(d->CheckFormatSupport(DXGI_FORMAT_R8G8B8A8_UNORM,&cs),"color support");
        check(d->CheckFormatSupport(DXGI_FORMAT_D32_FLOAT_S8X24_UINT,&ds),"depth support");
        if(!cq||!dq)throw std::runtime_error("4x unavailable");
        auto v0=compile(hlsl,"Full","vs_5_0"),v1=compile(hlsl,"Edge","vs_5_0");
        auto p0=compile(hlsl,"Solid","ps_5_0"),p1=compile(hlsl,"Swatch","ps_5_0");
        ComPtr<ID3D11VertexShader>full,edge;ComPtr<ID3D11PixelShader>solid,swatch;
        check(d->CreateVertexShader(v0->GetBufferPointer(),v0->GetBufferSize(),nullptr,&full),"full VS");
        check(d->CreateVertexShader(v1->GetBufferPointer(),v1->GetBufferSize(),nullptr,&edge),"edge VS");
        check(d->CreatePixelShader(p0->GetBufferPointer(),p0->GetBufferSize(),nullptr,&solid),"solid PS");
        check(d->CreatePixelShader(p1->GetBufferPointer(),p1->GetBufferSize(),nullptr,&swatch),"swatch PS");
        D3D11_RASTERIZER_DESC rs{};rs.FillMode=D3D11_FILL_SOLID;rs.CullMode=D3D11_CULL_NONE;
        rs.DepthClipEnable=TRUE;rs.MultisampleEnable=TRUE;rs.ScissorEnable=TRUE;
        ComPtr<ID3D11RasterizerState> raster;check(d->CreateRasterizerState(&rs,&raster),"raster");
        c->RSSetState(raster.Get());D3D11_RECT sc{0,0,LONG(W),LONG(H)};c->RSSetScissorRects(1,&sc);
        c->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
        D3D11_BUFFER_DESC cb{};cb.ByteWidth=16;cb.Usage=D3D11_USAGE_DEFAULT;cb.BindFlags=D3D11_BIND_CONSTANT_BUFFER;
        ComPtr<ID3D11Buffer> constants;check(d->CreateBuffer(&cb,nullptr,&constants),"constant buffer");
        c->VSSetConstantBuffers(0,1,constants.GetAddressOf());
        std::ofstream out(std::filesystem::path(argv[1]),std::ios::binary);
        const float bg[]={19.f/255,23.f/255,31.f/255,0};
        std::vector<std::array<float,2>> positions;
        for(UINT n:{1u,4u}){
            D3D11_TEXTURE2D_DESC t{};t.Width=W;t.Height=H;t.ArraySize=t.MipLevels=1;t.Format=DXGI_FORMAT_R8G8B8A8_UNORM;
            t.BindFlags=D3D11_BIND_RENDER_TARGET|D3D11_BIND_SHADER_RESOURCE;t.SampleDesc.Count=n;
            ComPtr<ID3D11Texture2D>color,depth,res,stage;check(d->CreateTexture2D(&t,nullptr,&color),"color");
            t.Format=DXGI_FORMAT_R32G8X24_TYPELESS;t.BindFlags=D3D11_BIND_DEPTH_STENCIL|D3D11_BIND_SHADER_RESOURCE;
            check(d->CreateTexture2D(&t,nullptr,&depth),"depth");
            D3D11_DEPTH_STENCIL_VIEW_DESC zv{};zv.Format=DXGI_FORMAT_D32_FLOAT_S8X24_UINT;
            zv.ViewDimension=n==4?D3D11_DSV_DIMENSION_TEXTURE2DMS:D3D11_DSV_DIMENSION_TEXTURE2D;
            ComPtr<ID3D11DepthStencilView>dz;check(d->CreateDepthStencilView(depth.Get(),&zv,&dz),"DSV");
            ComPtr<ID3D11RenderTargetView>rt;check(d->CreateRenderTargetView(color.Get(),nullptr,&rt),"RTV");
            c->ClearRenderTargetView(rt.Get(),bg);c->ClearDepthStencilView(dz.Get(),D3D11_CLEAR_DEPTH|D3D11_CLEAR_STENCIL,1,0);
            c->OMSetRenderTargets(1,rt.GetAddressOf(),dz.Get());
            c->VSSetShader(edge.Get(),nullptr,0);c->PSSetShader(solid.Get(),nullptr,0);
            for(UINT i=0;i<64;i++){
                const UINT orient=i<16?0:i<32?1:2;
                struct Payload {float edgeLimit;UINT orient;UINT unused[2];};
                Payload p{(float(i<32?i%16:i-32)+.5f)/16.0f,orient,{0,0}};
                c->UpdateSubresource(constants.Get(),0,nullptr,&p,0,0);
                D3D11_VIEWPORT vp{float(i),0,1,1,0,1};c->RSSetViewports(1,&vp);c->Draw(3,0);
            }
            if(n==4){
                D3D11_VIEWPORT vp{0,0,float(W),float(H),0,1};c->RSSetViewports(1,&vp);D3D11_RECT crop{0,1,LONG(W),LONG(H)};
                c->RSSetScissorRects(1,&crop);
                c->VSSetShader(full.Get(),nullptr,0);c->PSSetShader(swatch.Get(),nullptr,0);c->Draw(3,0);
                c->RSSetScissorRects(1,&sc);
                Reader reader(d.Get(),c.Get());auto samples=reader.fetch(color.Get(),depth.Get());
                out.write(reinterpret_cast<const char*>(samples.data()),samples.size()*sizeof(Record));
                for(unsigned sq=0;sq<4;sq++)positions.push_back({samples[sq].x,samples[sq].y});
            }
            c->OMSetRenderTargets(0,nullptr,nullptr);
            color->GetDesc(&t);t.SampleDesc.Count=1;t.BindFlags=0;
            check(d->CreateTexture2D(&t,nullptr,&res),"resolve surface");
            if(n==1)c->CopyResource(res.Get(),color.Get());else c->ResolveSubresource(res.Get(),0,color.Get(),0,t.Format);
            t.Usage=D3D11_USAGE_STAGING;t.CPUAccessFlags=D3D11_CPU_ACCESS_READ;
            check(d->CreateTexture2D(&t,nullptr,&stage),"staging");
            c->CopyResource(stage.Get(),res.Get());
            D3D11_MAPPED_SUBRESOURCE mapped{};check(c->Map(stage.Get(),0,D3D11_MAP_READ,0,&mapped),"Map");
            for(UINT row=0;row<H;row++)out.write(static_cast<const char*>(mapped.pData)+mapped.RowPitch*row,W*4);
            c->Unmap(stage.Get(),0);
        }
        if(!out)throw std::runtime_error("write fixture");
        std::printf("{\"vendor\":%u,\"device\":%u,\"feature_level\":%u,\"color\":28,\"depth\":20,\"count\":4,\"quality\":0,\"color_quality_levels\":%u,\"depth_quality_levels\":%u,\"color_support\":%u,\"depth_support\":%u,\"raster_multisample\":true,\"width\":%u,\"height\":%u,\"reported_offsets\":[",
            ad.VendorId,ad.DeviceId,unsigned(fl),cq,dq,cs,ds,W,H);
        for(unsigned j=0;j<positions.size();j++)std::printf("%s[%.9g,%.9g]",j?",":"",positions[j][0],positions[j][1]);
        std::puts("]}");
        return 0;
    } catch(const std::exception& e){std::fprintf(stderr,"%s\n",e.what());return 1;}
}

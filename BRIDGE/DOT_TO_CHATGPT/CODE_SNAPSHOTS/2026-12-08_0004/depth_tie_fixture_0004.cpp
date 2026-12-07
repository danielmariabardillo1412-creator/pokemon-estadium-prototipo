// Two flat opaque draws at one quantized D32FS8 depth; isolated hardware test.
#include "msaa_readback_0004.hpp"
#include <cstdio>
using namespace qa4;
const char* hlsl=R"(
cbuffer Run:register(b0) {float z;uint pick;float2 pad;}
float4 V(uint i:SV_VertexID):SV_Position {
    float2 p[3]={float2(-1,-1),float2(-1,3),float2(3,-1)};
    return float4(p[i],z,1);
}
float4 P():SV_Target {
    return pick==3u?float4(253,235,150,255)/255.0:float4(141,198,105,255)/255.0;
}
)";
int main(){
 try{
    ComPtr<ID3D11Device>d;ComPtr<ID3D11DeviceContext>c;
    check(D3D11CreateDevice(nullptr,D3D_DRIVER_TYPE_HARDWARE,nullptr,0,nullptr,0,D3D11_SDK_VERSION,&d,nullptr,&c),"device");
    auto vb=compile(hlsl,"V","vs_5_0"),pb=compile(hlsl,"P","ps_5_0");
    ComPtr<ID3D11VertexShader> vs;ComPtr<ID3D11PixelShader> ps;
    check(d->CreateVertexShader(vb->GetBufferPointer(),vb->GetBufferSize(),nullptr,&vs),"VS");
    check(d->CreatePixelShader(pb->GetBufferPointer(),pb->GetBufferSize(),nullptr,&ps),"PS");
    D3D11_TEXTURE2D_DESC t{};t.Width=t.Height=t.ArraySize=t.MipLevels=1;t.SampleDesc.Count=1;
    t.Format=DXGI_FORMAT_R8G8B8A8_UNORM;t.BindFlags=D3D11_BIND_RENDER_TARGET;
    ComPtr<ID3D11Texture2D>color,depth,stage;check(d->CreateTexture2D(&t,nullptr,&color),"color");
    t.BindFlags=0;t.Usage=D3D11_USAGE_STAGING;t.CPUAccessFlags=D3D11_CPU_ACCESS_READ;
    check(d->CreateTexture2D(&t,nullptr,&stage),"read");
    t.BindFlags=D3D11_BIND_DEPTH_STENCIL;t.Usage=D3D11_USAGE_DEFAULT;t.CPUAccessFlags=0;t.Format=DXGI_FORMAT_D32_FLOAT_S8X24_UINT;
    check(d->CreateTexture2D(&t,nullptr,&depth),"depth");
    ComPtr<ID3D11RenderTargetView>rt;ComPtr<ID3D11DepthStencilView>dz;
    check(d->CreateRenderTargetView(color.Get(),nullptr,&rt),"RTV");
    check(d->CreateDepthStencilView(depth.Get(),nullptr,&dz),"DSV");
    D3D11_DEPTH_STENCIL_DESC zz{};zz.DepthEnable=TRUE;zz.DepthWriteMask=D3D11_DEPTH_WRITE_MASK_ALL;zz.DepthFunc=D3D11_COMPARISON_LESS_EQUAL;
    ComPtr<ID3D11DepthStencilState>eq,less;check(d->CreateDepthStencilState(&zz,&eq),"LEQUAL");
    zz.DepthFunc=D3D11_COMPARISON_LESS;check(d->CreateDepthStencilState(&zz,&less),"LESS");
    D3D11_BUFFER_DESC cb{};cb.ByteWidth=16;cb.Usage=D3D11_USAGE_DEFAULT;cb.BindFlags=D3D11_BIND_CONSTANT_BUFFER;
    ComPtr<ID3D11Buffer> constants;check(d->CreateBuffer(&cb,nullptr,&constants),"constant");
    c->VSSetConstantBuffers(0,1,constants.GetAddressOf());c->PSSetConstantBuffers(0,1,constants.GetAddressOf());
    c->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
    c->VSSetShader(vs.Get(),nullptr,0);c->PSSetShader(ps.Get(),nullptr,0);
    D3D11_VIEWPORT vp{0,0,1,1,0,1};c->RSSetViewports(1,&vp);
    D3D11_RASTERIZER_DESC rs{};rs.FillMode=D3D11_FILL_SOLID;rs.CullMode=D3D11_CULL_NONE;rs.DepthClipEnable=TRUE;
    ComPtr<ID3D11RasterizerState> raster;check(d->CreateRasterizerState(&rs,&raster),"raster");c->RSSetState(raster.Get());
    std::printf("{\"depth\":0.9951724410057068,\"order\":[");
    const unsigned seq[][2]={{3,6},{6,3},{3,6},{6,3}};
    for(unsigned m=0;m<4;m++){
        const float bg[4]={0,0,0,0};c->ClearRenderTargetView(rt.Get(),bg);
        c->ClearDepthStencilView(dz.Get(),D3D11_CLEAR_DEPTH,1,0);c->OMSetRenderTargets(1,rt.GetAddressOf(),dz.Get());
        c->OMSetDepthStencilState(m<2?eq.Get():less.Get(),0);
        for(unsigned j:seq[m]){
            struct Data{float z;unsigned pick;float v[2];};
            Data a{0.9951724410057068f,j,{0,0}};
            c->UpdateSubresource(constants.Get(),0,nullptr,&a,0,0);c->Draw(3,0);
        }
        c->OMSetRenderTargets(0,nullptr,nullptr);c->CopyResource(stage.Get(),color.Get());
        D3D11_MAPPED_SUBRESOURCE map{};check(c->Map(stage.Get(),0,D3D11_MAP_READ,0,&map),"fixture map");
        auto p=static_cast<const unsigned char*>(map.pData);
        if(unsigned(p[0])!=(seq[m][m<2?1:0]==3?253:141))throw std::runtime_error("tie fixture did not discriminate");
        std::printf("%s{\"depth_func\":\"%s\",\"draws\":[%u,%u],\"rgba\":[%u,%u,%u,%u]}",m?",":"",m<2?"LESS_EQUAL":"LESS",seq[m][0],seq[m][1],p[0],p[1],p[2],p[3]);
        c->Unmap(stage.Get(),0);
    }
    std::puts("]}");return 0;
 } catch(const std::exception& e){std::fprintf(stderr,"%s\n",e.what());return 1;}
}

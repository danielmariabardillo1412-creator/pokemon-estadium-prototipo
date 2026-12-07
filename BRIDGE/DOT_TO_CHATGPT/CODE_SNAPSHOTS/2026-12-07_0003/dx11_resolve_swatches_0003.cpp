// Standalone synthetic DX11 test. No project assets; checks native RGBA8 MSAA resolve and sRGB SRV.
#include <d3d11.h>
#include <d3dcompiler.h>
#include <wrl/client.h>
#include <cstdio>
#include <cstring>
#include <stdexcept>
using Microsoft::WRL::ComPtr;
static void check(HRESULT h){if(FAILED(h))throw std::runtime_error("D3D call failed");}
static const char* H=R"(
Texture2D tex:register(t0);
float4 V(uint i:SV_VertexID):SV_Position {
    float2 p[3]={float2(-1,-1),float2(-1,3),float2(3,-1)};
    return float4(p[i],0,1);
}
float4 P(float4 at:SV_Position,out uint coverage:SV_Coverage):SV_Target {
    uint count=uint(at.x);
    coverage=(1u<<count)-1;
    return float4(1,1,1,1);
}
float4 C(float4 at:SV_Position):SV_Target {
    float3 l=tex.Load(int3(int(at.x),0,0)).rgb;
    float3 h=1.055*pow(max(l,0),1./2.4)-.055;
    return float4(l.r<=.0031308?12.92*l.r:h.r,l.g,l.b,1);
}
)";
static ComPtr<ID3DBlob> compile(const char* entry,const char* profile) {
    ComPtr<ID3DBlob> code,msg;
    auto r=D3DCompile(H,strlen(H),nullptr,nullptr,nullptr,entry,profile,0,0,&code,&msg);
    if(FAILED(r)&&msg)std::fputs((char*)msg->GetBufferPointer(),stderr);
    check(r);return code;
}
int main(){
    try {
        ComPtr<ID3D11Device>d;ComPtr<ID3D11DeviceContext>c;
        check(D3D11CreateDevice(nullptr,D3D_DRIVER_TYPE_HARDWARE,nullptr,0,nullptr,0,D3D11_SDK_VERSION,&d,nullptr,&c));
        D3D11_TEXTURE2D_DESC t{};t.Width=5;t.Height=t.ArraySize=t.MipLevels=1;t.Format=DXGI_FORMAT_R8G8B8A8_UNORM;
        t.BindFlags=D3D11_BIND_RENDER_TARGET;t.SampleDesc.Count=4;
        ComPtr<ID3D11Texture2D> ms,single,read;check(d->CreateTexture2D(&t,nullptr,&ms));
        t.SampleDesc.Count=1;check(d->CreateTexture2D(&t,nullptr,&single));
        t.BindFlags=0;t.Usage=D3D11_USAGE_STAGING;t.CPUAccessFlags=D3D11_CPU_ACCESS_READ;
        check(d->CreateTexture2D(&t,nullptr,&read));
        auto vb=compile("V","vs_5_0"),pb=compile("P","ps_5_0"),cb=compile("C","ps_5_0");
        ComPtr<ID3D11VertexShader> vs;ComPtr<ID3D11PixelShader> ps,cp;
        check(d->CreateVertexShader(vb->GetBufferPointer(),vb->GetBufferSize(),nullptr,&vs));
        check(d->CreatePixelShader(pb->GetBufferPointer(),pb->GetBufferSize(),nullptr,&ps));
        check(d->CreatePixelShader(cb->GetBufferPointer(),cb->GetBufferSize(),nullptr,&cp));
        ComPtr<ID3D11RenderTargetView> rt,cr;
        check(d->CreateRenderTargetView(ms.Get(),nullptr,&rt));check(d->CreateRenderTargetView(single.Get(),nullptr,&cr));
        D3D11_RASTERIZER_DESC rs{};rs.FillMode=D3D11_FILL_SOLID;rs.CullMode=D3D11_CULL_NONE;
        rs.DepthClipEnable=TRUE;rs.MultisampleEnable=TRUE;ComPtr<ID3D11RasterizerState> raster;
        check(d->CreateRasterizerState(&rs,&raster));c->RSSetState(raster.Get());
        D3D11_VIEWPORT vp{0,0,5,1,0,1};c->RSSetViewports(1,&vp);
        c->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
        c->VSSetShader(vs.Get(),nullptr,0);c->PSSetShader(ps.Get(),nullptr,0);
        const float bg[4]={19.f/255,23.f/255,31.f/255,0};c->ClearRenderTargetView(rt.Get(),bg);
        c->OMSetRenderTargets(1,rt.GetAddressOf(),nullptr);c->Draw(3,0);c->OMSetRenderTargets(0,nullptr,nullptr);
        c->ResolveSubresource(single.Get(),0,ms.Get(),0,DXGI_FORMAT_R8G8B8A8_UNORM);
        c->CopyResource(read.Get(),single.Get());D3D11_MAPPED_SUBRESOURCE mapped{};
        check(c->Map(read.Get(),0,D3D11_MAP_READ,0,&mapped));
        auto p=static_cast<const unsigned char*>(mapped.pData);
        std::printf("{\"msaa_alpha\":[%u,%u,%u,%u,%u],\"background_alpha\":%u,",p[3],p[7],p[11],p[15],p[19],p[3]);
        c->Unmap(read.Get(),0);
        const unsigned char values[]={0,0,0,255,10,10,10,255,64,64,64,255,128,128,128,255,255,255,255,255};
        D3D11_TEXTURE2D_DESC sr{};sr.Width=5;sr.Height=sr.ArraySize=sr.MipLevels=1;sr.Format=DXGI_FORMAT_R8G8B8A8_UNORM_SRGB;
        sr.SampleDesc.Count=1;sr.BindFlags=D3D11_BIND_SHADER_RESOURCE;
        D3D11_SUBRESOURCE_DATA bytes{values,20,20};
        ComPtr<ID3D11Texture2D> tex;ComPtr<ID3D11ShaderResourceView> view;
        check(d->CreateTexture2D(&sr,&bytes,&tex));check(d->CreateShaderResourceView(tex.Get(),nullptr,&view));
        c->PSSetShader(cp.Get(),nullptr,0);c->PSSetShaderResources(0,1,view.GetAddressOf());
        c->OMSetRenderTargets(1,cr.GetAddressOf(),nullptr);c->Draw(3,0);c->OMSetRenderTargets(0,nullptr,nullptr);
        c->CopyResource(read.Get(),single.Get());check(c->Map(read.Get(),0,D3D11_MAP_READ,0,&mapped));
        p=static_cast<const unsigned char*>(mapped.pData);
        std::printf("\"srgb_input\":[0,10,64,128,255],\"roundtrip\":[%u,%u,%u,%u,%u],\"linear_quantized\":[%u,%u,%u,%u,%u]}\n",
            p[0],p[4],p[8],p[12],p[16],p[1],p[5],p[9],p[13],p[17]);c->Unmap(read.Get(),0);
        return 0;
    } catch(const std::exception& e){std::fprintf(stderr,"%s\n",e.what());return 1;}
}

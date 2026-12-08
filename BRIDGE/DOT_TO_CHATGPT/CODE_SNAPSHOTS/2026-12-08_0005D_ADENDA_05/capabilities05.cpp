#include "msaa_readback_0004.hpp"
#include <dxgi.h>
#include <d3d11sdklayers.h>
#include <iostream>
using namespace qa4;
void emit(const char* type,unsigned id,HRESULT hr,unsigned value=0){
 std::cout<<type<<" "<<id<<" "<<uint32_t(hr)<<" "<<value<<"\n";
}
void texture(ID3D11Device* d,DXGI_FORMAT format,UINT count,UINT flags,unsigned id,
 DXGI_FORMAT rtv,DXGI_FORMAT dsv,DXGI_FORMAT srv){
 D3D11_TEXTURE2D_DESC t{};t.Width=900;t.Height=650;t.MipLevels=t.ArraySize=1;t.Format=format;t.SampleDesc.Count=count;t.BindFlags=flags;
 ComPtr<ID3D11Texture2D> p;auto r=d->CreateTexture2D(&t,nullptr,&p);emit("texture",id,r,flags);
 if(FAILED(r))return;
 p->GetDesc(&t);std::cout<<"desc "<<id<<" "<<t.Width<<" "<<t.Height<<" "<<t.Format<<" "<<t.SampleDesc.Count<<" "<<t.SampleDesc.Quality<<" "<<t.BindFlags<<" "<<t.MipLevels<<" "<<t.ArraySize<<" "<<t.Usage<<" "<<t.CPUAccessFlags<<" "<<t.MiscFlags<<"\n";
 if(rtv!=DXGI_FORMAT_UNKNOWN){D3D11_RENDER_TARGET_VIEW_DESC v{};v.Format=rtv;v.ViewDimension=count==4?D3D11_RTV_DIMENSION_TEXTURE2DMS:D3D11_RTV_DIMENSION_TEXTURE2D;
  ComPtr<ID3D11RenderTargetView> h;emit("rtv",id,d->CreateRenderTargetView(p.Get(),&v,&h),rtv);}
 if(dsv!=DXGI_FORMAT_UNKNOWN){D3D11_DEPTH_STENCIL_VIEW_DESC v{};v.Format=dsv;v.ViewDimension=D3D11_DSV_DIMENSION_TEXTURE2DMS;
  ComPtr<ID3D11DepthStencilView> h;emit("dsv",id,d->CreateDepthStencilView(p.Get(),&v,&h),dsv);}
 if(srv!=DXGI_FORMAT_UNKNOWN){D3D11_SHADER_RESOURCE_VIEW_DESC v{};v.Format=srv;v.ViewDimension=D3D11_SRV_DIMENSION_TEXTURE2DMS;
  ComPtr<ID3D11ShaderResourceView> h;emit("srv",id,d->CreateShaderResourceView(p.Get(),&v,&h),srv);}
}
int main(int argc,char** argv){
 if(argc!=2)return 2;
 auto type=std::string(argv[1])=="warp"?D3D_DRIVER_TYPE_WARP:D3D_DRIVER_TYPE_HARDWARE;
 ComPtr<ID3D11Device>d;ComPtr<ID3D11DeviceContext>c;D3D_FEATURE_LEVEL level{};
 auto r=D3D11CreateDevice(nullptr,type,nullptr,0,nullptr,0,D3D11_SDK_VERSION,&d,&level,&c);emit("device",type,r,level);if(FAILED(r))return 3;
 ComPtr<IDXGIDevice> dx;ComPtr<IDXGIAdapter> adapter;DXGI_ADAPTER_DESC ad{};
 check(d.As(&dx),"DXGI");check(dx->GetAdapter(&adapter),"adapter");check(adapter->GetDesc(&ad),"desc");
 LARGE_INTEGER umd{};auto vh=adapter->CheckInterfaceSupport(__uuidof(IDXGIDevice),&umd);
 std::wcout<<L"adapter "<<ad.Description<<L"\n";
 std::cout<<"ids "<<ad.VendorId<<" "<<ad.DeviceId<<" "<<ad.AdapterLuid.HighPart<<" "<<ad.AdapterLuid.LowPart<<" "<<uint32_t(vh)<<" "<<umd.QuadPart<<"\n";
 const auto color=DXGI_FORMAT_R8G8B8A8_UNORM, depth=DXGI_FORMAT_R32G8X24_TYPELESS, dsv=DXGI_FORMAT_D32_FLOAT_S8X24_UINT, dsrv=DXGI_FORMAT_R32_FLOAT_X8X24_TYPELESS, none=DXGI_FORMAT_UNKNOWN;
 for(auto f:{color,depth,dsv,dsrv}){UINT s=0;auto ch=d->CheckFormatSupport(f,&s);emit("format",f,ch,s);
  for(unsigned n:{1u,4u}){UINT q=0;auto hr=d->CheckMultisampleQualityLevels(f,n,&q);emit(n==4?"quality4":"quality1",f,hr,q);}}
 auto checks=[&]{
 texture(d.Get(),color,4,32,1,color,none,none);
 texture(d.Get(),color,4,40,2,color,none,color);
 texture(d.Get(),depth,4,64,3,none,dsv,none);
 texture(d.Get(),color,4,8,4,none,none,color);
 texture(d.Get(),depth,4,8,5,none,none,dsrv);
 texture(d.Get(),color,1,32,6,color,none,none);
 };
 checks();
 d.Reset();c.Reset(); dx.Reset();adapter.Reset();
 r=D3D11CreateDevice(nullptr,type,nullptr,D3D11_CREATE_DEVICE_DEBUG,nullptr,0,D3D11_SDK_VERSION,&d,&level,&c);
 emit("debug_device",type,r,level);
 if(SUCCEEDED(r)){
  ComPtr<ID3D11InfoQueue> q;auto qr=d.As(&q);emit("debug_queue",type,qr);if(q)q->ClearStoredMessages();
  std::cout<<"debug_begin\n";checks();
  if(q)for(UINT64 j=0;j<q->GetNumStoredMessages();++j){SIZE_T sz=0;q->GetMessage(j,nullptr,&sz);std::vector<uint8_t> v(sz);auto* m=reinterpret_cast<D3D11_MESSAGE*>(v.data()); if(SUCCEEDED(q->GetMessage(j,m,&sz)))std::cout<<"debug "<<m->Severity<<" "<<m->ID<<" "<<m->pDescription<<"\n";}
 }
 return 0;
}


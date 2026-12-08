#pragma once
#include "msaa_readback_0004.hpp"
#include <iostream>
#include <iomanip>
#include <string>
namespace a04 {
using namespace qa4;
inline void hr(HRESULT h,const char* s){std::cerr<<"[hr] "<<s<<" "<<std::hex<<uint32_t(h)<<std::dec<<"\n";check(h,s);}
inline void describe(ID3D11Texture2D* p,const char* tag){
 D3D11_TEXTURE2D_DESC t{};p->GetDesc(&t);
 std::cerr<<"[desc] "<<tag<<" "<<t.Width<<" "<<t.Height<<" "<<t.Format<<" "<<t.SampleDesc.Count<<" "<<t.SampleDesc.Quality<<" "<<t.BindFlags<<" "<<t.Usage<<" "<<t.CPUAccessFlags<<" "<<t.MiscFlags<<" "<<t.MipLevels<<" "<<t.ArraySize<<"\n";
}
struct Raw { float rgba[4], depth, x, y, unused; };
static_assert(sizeof(Raw)==32);
inline ComPtr<ID3D11Texture2D> clone(ID3D11Device* d,ID3D11DeviceContext* c,ID3D11Texture2D* src,const char* tag){
 D3D11_TEXTURE2D_DESC desc{};src->GetDesc(&desc);
 if(desc.SampleDesc.Count!=4)throw std::runtime_error("clone requires exact 4x source");
 desc.BindFlags=D3D11_BIND_SHADER_RESOURCE;
 ComPtr<ID3D11Texture2D> p;hr(d->CreateTexture2D(&desc,nullptr,&p),tag);
 describe(p.Get(),tag); c->CopyResource(p.Get(),src); std::cerr<<"[cmd] CopyResource 4x "<<tag<<"\n";return p;
}
inline void independent(ID3D11Device* d,ID3D11DeviceContext* c,ID3D11Texture2D* color,ID3D11Texture2D* depth,unsigned x,unsigned y,const std::filesystem::path& out){
 D3D11_SHADER_RESOURCE_VIEW_DESC v{};v.ViewDimension=D3D11_SRV_DIMENSION_TEXTURE2DMS;v.Format=DXGI_FORMAT_R8G8B8A8_UNORM;
 ComPtr<ID3D11ShaderResourceView> rc,rz;hr(d->CreateShaderResourceView(color,&v,&rc),"E/color MS SRV");
 v.Format=DXGI_FORMAT_R32_FLOAT_X8X24_TYPELESS;hr(d->CreateShaderResourceView(depth,&v,&rz),"E/depth MS SRV");
 std::ofstream f(out,std::ios::binary);if(!f)throw std::runtime_error("open independent");
 for(unsigned i=0;i<4;i++){
  const auto code=std::string(R"(
Texture2DMS<float4,4> inp:register(t0);
Texture2DMS<float,4> dep:register(t1);
RWByteAddressBuffer dst:register(u0);
[numthreads(1,1,1)] void Main(){
)")+"int2 xy=int2("+std::to_string(x)+","+std::to_string(y)+"); const int s="+std::to_string(i)+R"(;
dst.Store4(0,asuint(inp.Load(xy,s)));
dst.Store(16,asuint(dep.Load(xy,s)));
dst.Store2(20,asuint(inp.GetSamplePosition(s)));
dst.Store(28,s);
}
)";
  auto b=compile(code.c_str(),"Main","cs_5_0");
  ComPtr<ID3D11ComputeShader> cs;hr(d->CreateComputeShader(b->GetBufferPointer(),b->GetBufferSize(),nullptr,&cs),"E/fixed sample CS");
  D3D11_BUFFER_DESC q{};q.ByteWidth=sizeof(Raw);q.BindFlags=D3D11_BIND_UNORDERED_ACCESS;q.MiscFlags=D3D11_RESOURCE_MISC_BUFFER_ALLOW_RAW_VIEWS;
  ComPtr<ID3D11Buffer> buf,cpu;hr(d->CreateBuffer(&q,nullptr,&buf),"E/raw UAV buffer");
  D3D11_UNORDERED_ACCESS_VIEW_DESC u{};u.ViewDimension=D3D11_UAV_DIMENSION_BUFFER;u.Format=DXGI_FORMAT_R32_TYPELESS;u.Buffer.NumElements=8;u.Buffer.Flags=D3D11_BUFFER_UAV_FLAG_RAW;
  ComPtr<ID3D11UnorderedAccessView> dest;hr(d->CreateUnorderedAccessView(buf.Get(),&u,&dest),"E/raw UAV view");
  q.BindFlags=q.MiscFlags=0;q.Usage=D3D11_USAGE_STAGING;q.CPUAccessFlags=D3D11_CPU_ACCESS_READ;
  hr(d->CreateBuffer(&q,nullptr,&cpu),"E/staging");
  ID3D11ShaderResourceView* srv[2]{rc.Get(),rz.Get()},*off[2]{};
  ID3D11UnorderedAccessView* clear=nullptr;
  c->CSSetShader(cs.Get(),nullptr,0);c->CSSetShaderResources(0,2,srv);c->CSSetUnorderedAccessViews(0,1,dest.GetAddressOf(),nullptr);
  c->Dispatch(1,1,1);std::cerr<<"[cmd] Dispatch E fixed index "<<i<<"\n";
  c->CSSetShaderResources(0,2,off);c->CSSetUnorderedAccessViews(0,1,&clear,nullptr);c->CSSetShader(nullptr,nullptr,0);
  c->CopyResource(cpu.Get(),buf.Get());
  D3D11_MAPPED_SUBRESOURCE mapped{};hr(c->Map(cpu.Get(),0,D3D11_MAP_READ,0,&mapped),"E/Map");
  f.write(static_cast<const char*>(mapped.pData),sizeof(Raw));c->Unmap(cpu.Get(),0);
 }
 if(!f)throw std::runtime_error("independent readback output");
}
template<class R,class P>
void probe(ID3D11Device* d,ID3D11DeviceContext* c,ID3D11Texture2D* color,ID3D11Texture2D* depth,
 qa4::Reader& reader,const std::filesystem::path& base,std::string mode,unsigned x,unsigned y,R resolve,P capture){
 if(mode!="A"&&mode!="B"&&mode!="C"&&mode!="D"&&mode!="E"&&mode!="S")throw std::runtime_error("mode");
 D3D11_TEXTURE2D_DESC desc{};color->GetDesc(&desc);if(x>=desc.Width||y>=desc.Height)throw std::runtime_error("probe coordinate");
 std::cerr<<"[cmd] begin "<<mode<<" after final draw\n";describe(color,"source rgba");describe(depth,"source d32");
 c->OMSetRenderTargets(0,nullptr,nullptr);std::cerr<<"[cmd] OM unbind\n";
 auto take=[&](std::string tag,bool ind,bool direct=false){
  auto rc=direct?ComPtr<ID3D11Texture2D>(color):clone(d,c,color,"color-slot0");
  auto rz=direct?ComPtr<ID3D11Texture2D>(depth):clone(d,c,depth,"depth-slot0");
  const auto path=base.string()+"-"+tag;
  if(ind){independent(d,c,rc.Get(),rz.Get(),x,y,path+".fixed");return;}
  std::cerr<<"[cmd] Dispatch historical 4 indices "<<tag<<"\n";
  auto samples=reader.fetch(rc.Get(),rz.Get());
  std::ofstream f(path+".packed",std::ios::binary);
  f.write(reinterpret_cast<const char*>(&samples[(y*desc.Width+x)*4]),4*sizeof(qa4::Record));if(!f)throw std::runtime_error("packed output");
 };
 auto res=[&](){resolve();std::cerr<<"[cmd] ResolveSubresource source4x sub0 to target1x sub0\n";};
 auto cap=[&](){capture();std::cerr<<"[cmd] Capture target1x CopyResource to staging then Map\n";};
 if(mode=="A")take("pre",false);
 if(mode=="B"){res();take("post-resolve",false);}
 if(mode=="C"){res();cap();take("historical",false);}
 if(mode=="D"){if((desc.BindFlags&D3D11_BIND_SHADER_RESOURCE)!=0)take("direct",true,true);else std::cerr<<"[limit] no SRV bind on original\n";take("pre",false);res();take("post-resolve",false);}
 if(mode=="E")take("independent",true);
 if(mode=="S"){take("pre",false);take("fixed-pre",true);res();take("post-resolve",false);take("fixed-post-resolve",true);cap();take("post-capture",false);take("fixed-post-capture",true);}
 res(); // F: independent final resolve, never used to extract samples
}
}


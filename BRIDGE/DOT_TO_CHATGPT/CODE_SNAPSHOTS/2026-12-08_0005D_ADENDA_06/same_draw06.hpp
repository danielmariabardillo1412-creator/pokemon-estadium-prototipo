#pragma once
#include "a04_readers.hpp"
#include <sstream>
namespace qa06 {
using namespace qa4;
struct Bank {
 ID3D11Device* d;ID3D11DeviceContext* c;
 std::array<ComPtr<ID3D11Texture2D>,7> textures;
 std::array<ComPtr<ID3D11RenderTargetView>,7> views;
 bool trace;
 std::vector<std::array<unsigned,2>> points;
 Bank(ID3D11Device* dev,ID3D11DeviceContext* ctx,const std::filesystem::path& dir):d(dev),c(ctx),trace(std::getenv("PORT_QA06_TRACE")!=nullptr){
  std::ifstream in(dir/"points.txt");unsigned x,y;
  while(in>>x>>y){if(x>=900||y>=650)throw std::runtime_error("invalid focal point");points.push_back({x,y});}
  if(points.empty()||points.size()>64||!in.eof())throw std::runtime_error("invalid focal plan");
 }
 void bind(ID3D11Texture2D* col,ID3D11RenderTargetView* target,ID3D11DepthStencilView* depth){
  if(!trace)return;
  D3D11_TEXTURE2D_DESC t{};col->GetDesc(&t);
  if(t.Width!=900||t.Height!=650||t.Format!=DXGI_FORMAT_R8G8B8A8_UNORM||t.SampleDesc.Count!=4||t.SampleDesc.Quality!=0||t.BindFlags!=40)throw std::runtime_error("wrong focal contract");
  t.Format=DXGI_FORMAT_R32G32B32A32_FLOAT;
  ID3D11RenderTargetView* rts[8]{target};
  for(unsigned i=0;i<7;i++){
   if(!textures[i]){
    a04::hr(d->CreateTexture2D(&t,nullptr,&textures[i]),"MRT float resource");
    a04::hr(d->CreateRenderTargetView(textures[i].Get(),nullptr,&views[i]),"MRT float RTV");
   }
   const float bg[4]={-1,-1,-1,-1};
   c->ClearRenderTargetView(views[i].Get(),bg);rts[i+1]=views[i].Get();
  }
  c->OMSetRenderTargets(8,rts,depth);std::cerr<<"[qa06] same draw, 7 lateral MRT targets, independent blending unchanged\n";
 }
 void fetch(ID3D11Texture2D* col,ID3D11Texture2D* depth,const std::filesystem::path& path){
  c->OMSetRenderTargets(0,nullptr,nullptr);
  auto rc=a04::clone(d,c,col,"focal color copy");
  auto rz=a04::clone(d,c,depth,"focal depth copy");
  std::array<ComPtr<ID3D11ShaderResourceView>,9> src;
  ID3D11ShaderResourceView* bound[9]{},*nulls[9]{};
  D3D11_SHADER_RESOURCE_VIEW_DESC s{};s.ViewDimension=D3D11_SRV_DIMENSION_TEXTURE2DMS;
  s.Format=DXGI_FORMAT_R8G8B8A8_UNORM;a04::hr(d->CreateShaderResourceView(rc.Get(),&s,&src[0]),"focal color SRV");
  s.Format=DXGI_FORMAT_R32_FLOAT_X8X24_TYPELESS;a04::hr(d->CreateShaderResourceView(rz.Get(),&s,&src[1]),"focal depth SRV");
  if(trace)for(unsigned i=0;i<7;i++){
   s.Format=DXGI_FORMAT_R32G32B32A32_FLOAT;a04::hr(d->CreateShaderResourceView(textures[i].Get(),&s,&src[i+2]),"focal MRT SRV");
  }
  for(unsigned i=0;i<9;i++)bound[i]=src[i].Get();
  const unsigned lanes=trace?9u:2u;
  std::ostringstream code;
  code<<"Texture2DMS<float4,4> C:register(t0); Texture2DMS<float,4> Z:register(t1);\n";
  if(trace)for(unsigned i=0;i<7;i++)code<<"Texture2DMS<float4,4> V"<<i<<":register(t"<<(i+2)<<");\n";
  code<<"RWStructuredBuffer<float4> R:register(u0);\n[numthreads(1,1,1)] void Main(uint3 id:SV_DispatchThreadID){\n"
      <<"int2 xy["<<points.size()<<"]={";
  for(unsigned j=0;j<points.size();j++)code<<(j?",":"")<<"int2("<<points[j][0]<<","<<points[j][1]<<")";
  code<<"};int2 p=xy[id.x];\n";
  for(unsigned j=0;j<4;j++){
   code<<"{ uint o=(id.x*4+"<<j<<")*"<<lanes<<"; R[o]=C.Load(p,"<<j<<"); R[o+1]=float4(Z.Load(p,"<<j<<"),C.GetSamplePosition("<<j<<"),"<<j<<");\n";
   if(trace)for(unsigned i=0;i<7;i++)code<<"R[o+"<<(i+2)<<"]=V"<<i<<".Load(p,"<<j<<");\n";
   code<<"}\n";
  }
  code<<"}\n";auto text=code.str();auto byte=compile(text.c_str(),"Main","cs_5_0");
  ComPtr<ID3D11ComputeShader> cs;a04::hr(d->CreateComputeShader(byte->GetBufferPointer(),byte->GetBufferSize(),nullptr,&cs),"focal select CS");
  const UINT n=UINT(points.size())*4*lanes;
  D3D11_BUFFER_DESC b{};b.ByteWidth=n*16;b.BindFlags=D3D11_BIND_UNORDERED_ACCESS;b.MiscFlags=D3D11_RESOURCE_MISC_BUFFER_STRUCTURED;b.StructureByteStride=16;
  ComPtr<ID3D11Buffer> buf,cpu;a04::hr(d->CreateBuffer(&b,nullptr,&buf),"records");
  D3D11_UNORDERED_ACCESS_VIEW_DESC u{};u.ViewDimension=D3D11_UAV_DIMENSION_BUFFER;u.Buffer.NumElements=n;
  ComPtr<ID3D11UnorderedAccessView> dest;a04::hr(d->CreateUnorderedAccessView(buf.Get(),&u,&dest),"records UAV");
  b.Usage=D3D11_USAGE_STAGING;b.BindFlags=b.MiscFlags=b.StructureByteStride=0;b.CPUAccessFlags=D3D11_CPU_ACCESS_READ;a04::hr(d->CreateBuffer(&b,nullptr,&cpu),"records staging");
  c->CSSetShader(cs.Get(),nullptr,0);c->CSSetShaderResources(0,9,bound);c->CSSetUnorderedAccessViews(0,1,dest.GetAddressOf(),nullptr);
  c->Dispatch(UINT(points.size()),1,1);
  ID3D11UnorderedAccessView* off=nullptr;c->CSSetUnorderedAccessViews(0,1,&off,nullptr);c->CSSetShaderResources(0,9,nulls);c->CSSetShader(nullptr,nullptr,0);
  c->CopyResource(cpu.Get(),buf.Get());D3D11_MAPPED_SUBRESOURCE p{};
  a04::hr(c->Map(cpu.Get(),0,D3D11_MAP_READ,0,&p),"records Map");
  std::ofstream out(path,std::ios::binary);out.write((const char*)p.pData,b.ByteWidth);c->Unmap(cpu.Get(),0);
  if(!out)throw std::runtime_error("write focal evidence");
  std::cerr<<"[qa06] focal planes read pre-resolve\n";
 }
};
}

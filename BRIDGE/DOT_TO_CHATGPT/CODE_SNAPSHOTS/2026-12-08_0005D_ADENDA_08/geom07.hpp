#pragma once
// Local observability only. Pass through the original VS outputs and preserve PrimitiveID.
namespace qa07 {
using Microsoft::WRL::ComPtr;
inline void verify(HRESULT h,const char* label) {
 if(FAILED(h))throw std::runtime_error(std::string(label)+" HRESULT "+std::to_string(h));
}
inline void dump(ID3D11DeviceContext* ctx,ID3D11Device* dev,ID3D11Buffer* b,UINT bytes,const std::filesystem::path& out){
 D3D11_BUFFER_DESC s{};s.ByteWidth=bytes;s.Usage=D3D11_USAGE_STAGING;s.CPUAccessFlags=D3D11_CPU_ACCESS_READ;
 ComPtr<ID3D11Buffer> stage;verify(dev->CreateBuffer(&s,nullptr,stage.GetAddressOf()),"qa07 staging");
 ctx->CopyResource(stage.Get(),b);
 D3D11_MAPPED_SUBRESOURCE m{};verify(ctx->Map(stage.Get(),0,D3D11_MAP_READ,0,&m),"qa07 stage map");
 std::ofstream f(out,std::ios::binary);f.write(static_cast<const char*>(m.pData),bytes);
 ctx->Unmap(stage.Get(),0);if(!f)throw std::runtime_error("qa07 local write");
}
inline void draw(ID3D11DeviceContext* ctx,ID3DBlob* gs,UINT count,unsigned program){
 ComPtr<ID3D11Device> dev;ctx->GetDevice(dev.GetAddressOf());
 ComPtr<ID3D11GeometryShader> old; ctx->GSGetShader(old.GetAddressOf(),nullptr,nullptr);
 ComPtr<ID3D11Buffer> oldSO;ctx->SOGetTargets(1,oldSO.GetAddressOf());
 if(old||oldSO)throw std::runtime_error("qa07 existing GS or SO");
 ComPtr<ID3D11Buffer> ib;DXGI_FORMAT fmt{};UINT offset=0;
 ctx->IAGetIndexBuffer(ib.GetAddressOf(),&fmt,&offset);
 if(!ib||fmt!=DXGI_FORMAT_R32_UINT||offset!=0||count%3)throw std::runtime_error("qa07 IA binding");
 D3D11_BUFFER_DESC i{};ib->GetDesc(&i);
 if(i.ByteWidth!=count*4)throw std::runtime_error("qa07 IB size");
 D3D11_PRIMITIVE_TOPOLOGY topology{};ctx->IAGetPrimitiveTopology(&topology);
 if(topology!=D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST)throw std::runtime_error("qa07 topology");
 ComPtr<ID3D11RasterizerState> rs;ctx->RSGetState(rs.GetAddressOf());
 if(!rs)throw std::runtime_error("qa07 missing raster state");
 D3D11_RASTERIZER_DESC rd{};rs->GetDesc(&rd);
 std::fprintf(stderr,"[qa07-draw] program=%u count=%u first=0 base=0 instance=0 format=%u offset=%u topology=%u depthBias=%d slope=%.9g clamp=%.9g fill=%u cull=%u ccw=%d depthClip=%d scissor=%d msaa=%d\n",
  program,count,unsigned(fmt),offset,unsigned(topology),rd.DepthBias,rd.SlopeScaledDepthBias,rd.DepthBiasClamp,unsigned(rd.FillMode),unsigned(rd.CullMode),rd.FrontCounterClockwise,rd.DepthClipEnable,rd.ScissorEnable,rd.MultisampleEnable);
 const D3D11_SO_DECLARATION_ENTRY so[]={{0,"SV_Position",0,0,4,0},{0,"QA07ID",0,0,1,0}};
 const UINT stride=20;
 ComPtr<ID3D11GeometryShader> pass;
 verify(dev->CreateGeometryShaderWithStreamOutput(gs->GetBufferPointer(),gs->GetBufferSize(),so,2,&stride,1,0,nullptr,pass.GetAddressOf()),"qa07 SO GS");
 D3D11_BUFFER_DESC dst{};dst.ByteWidth=count*stride;dst.BindFlags=D3D11_BIND_STREAM_OUTPUT;
 ComPtr<ID3D11Buffer> soBuf;verify(dev->CreateBuffer(&dst,nullptr,soBuf.GetAddressOf()),"qa07 SO");
 UINT zero=0;ctx->GSSetShader(pass.Get(),nullptr,0);ctx->SOSetTargets(1,soBuf.GetAddressOf(),&zero);
 ctx->DrawIndexed(count,0,0);
 ID3D11Buffer* none=nullptr;ctx->SOSetTargets(1,&none,&zero);ctx->GSSetShader(nullptr,nullptr,0);
 const auto dir=std::filesystem::path(std::getenv("PORT_QA07_SO_DIR"));
 const auto stem="draw-"+std::to_string(program);
 dump(ctx,dev.Get(),ib.Get(),i.ByteWidth,dir/(stem+".private-ib"));
 dump(ctx,dev.Get(),soBuf.Get(),dst.ByteWidth,dir/(stem+".private-so"));
}
}

#pragma once
namespace qa08 {
using Microsoft::WRL::ComPtr;
inline ComPtr<ID3D11Buffer> observe(ID3D11DeviceContext* c,ID3DBlob* shader,ID3DBlob* gs,UINT count,unsigned program){
 ComPtr<ID3D11Device> d;c->GetDevice(d.GetAddressOf());
 ID3D11RenderTargetView* saved[8]{};ComPtr<ID3D11DepthStencilView> depth;
 c->OMGetRenderTargets(8,saved,depth.GetAddressOf());
 ComPtr<ID3D11RenderTargetView> holds[8];for(unsigned j=0;j<8;++j) holds[j].Attach(saved[j]);
 if(!depth||!saved[0])throw std::runtime_error("qa08: missing bank attachments");
 D3D11_DEPTH_STENCIL_VIEW_DESC dv{};depth->GetDesc(&dv);
 ComPtr<ID3D11Resource> res;saved[0]->GetResource(res.GetAddressOf());
 ComPtr<ID3D11Texture2D> original;qa07::verify(res.As(&original),"qa08 RT0 texture");
 D3D11_TEXTURE2D_DESC t{};original->GetDesc(&t);
 ComPtr<ID3D11DepthStencilState> ds;UINT ref=0;c->OMGetDepthStencilState(ds.GetAddressOf(),&ref);
 if(!ds)throw std::runtime_error("qa08: missing depth state");
 D3D11_DEPTH_STENCIL_DESC dd{};ds->GetDesc(&dd);
 if(t.Width!=900||t.Height!=650||t.Format!=DXGI_FORMAT_R8G8B8A8_UNORM||t.SampleDesc.Count!=4||t.SampleDesc.Quality!=0||t.BindFlags!=40||
     dv.Format!=DXGI_FORMAT_D32_FLOAT_S8X24_UINT||!dd.DepthEnable||dd.DepthWriteMask!=D3D11_DEPTH_WRITE_MASK_ALL||dd.DepthFunc!=D3D11_COMPARISON_LESS_EQUAL||dd.StencilEnable||program!=1||count!=10116)
   throw std::runtime_error("qa08: contract mismatch");
 ComPtr<ID3D11Texture2D> tmp;qa07::verify(d->CreateTexture2D(&t,nullptr,tmp.GetAddressOf()),"qa08 RT0 clone");
 D3D11_RENDER_TARGET_VIEW_DESC rv{};saved[0]->GetDesc(&rv);
 ComPtr<ID3D11RenderTargetView> view;qa07::verify(d->CreateRenderTargetView(tmp.Get(),&rv,view.GetAddressOf()),"qa08 RTV");
 const UINT bytes=count/3*4*32;
 std::vector<unsigned> zero(bytes/4);
 D3D11_SUBRESOURCE_DATA init{}; init.pSysMem=zero.data();
 D3D11_BUFFER_DESC b{};b.ByteWidth=bytes;b.Usage=D3D11_USAGE_DEFAULT;b.BindFlags=D3D11_BIND_UNORDERED_ACCESS;b.MiscFlags=D3D11_RESOURCE_MISC_BUFFER_ALLOW_RAW_VIEWS;
 ComPtr<ID3D11Buffer> records;qa07::verify(d->CreateBuffer(&b,&init,records.GetAddressOf()),"qa08 buffer");
 D3D11_UNORDERED_ACCESS_VIEW_DESC uv{};uv.Format=DXGI_FORMAT_R32_TYPELESS;uv.ViewDimension=D3D11_UAV_DIMENSION_BUFFER;uv.Buffer.NumElements=bytes/4;uv.Buffer.Flags=D3D11_BUFFER_UAV_FLAG_RAW;
 ComPtr<ID3D11UnorderedAccessView> out;qa07::verify(d->CreateUnorderedAccessView(records.Get(),&uv,out.GetAddressOf()),"qa08 UAV");
 ComPtr<ID3D11PixelShader> previous,ps;
 ID3D11ClassInstance* classes[256]{};UINT nclasses=256;c->PSGetShader(previous.GetAddressOf(),classes,&nclasses);
 for(UINT j=0;j<nclasses;++j) classes[j]->Release();
 if(nclasses||!previous)throw std::runtime_error("qa08: incompatible PS binding");
 qa07::verify(d->CreatePixelShader(shader->GetBufferPointer(),shader->GetBufferSize(),nullptr,ps.GetAddressOf()),"qa08 PS");
 ComPtr<ID3D11GeometryShader> pass,prevGS;
 c->GSGetShader(prevGS.GetAddressOf(),nullptr,nullptr);
 if(prevGS)throw std::runtime_error("qa08: unexpected GS");
 qa07::verify(d->CreateGeometryShader(gs->GetBufferPointer(),gs->GetBufferSize(),nullptr,pass.GetAddressOf()),"qa08 passthrough GS");
 c->OMSetRenderTargetsAndUnorderedAccessViews(1,view.GetAddressOf(),nullptr,1,1,out.GetAddressOf(),nullptr);
 c->GSSetShader(pass.Get(),nullptr,0);c->PSSetShader(ps.Get(),nullptr,0);
 c->DrawIndexed(count,0,0);
 ID3D11UnorderedAccessView* nullUAV=nullptr;
 c->OMSetRenderTargetsAndUnorderedAccessViews(1,view.GetAddressOf(),nullptr,1,1,&nullUAV,nullptr);
 c->OMSetRenderTargets(8,saved,depth.Get());
 c->GSSetShader(nullptr,nullptr,0);c->PSSetShader(previous.Get(),nullptr,0);
 std::fprintf(stderr,"[qa08] pretest program=%u count=%u format=%u bind=%u width=%u height=%u samples=%u quality=%u dsv=null replay_dsv_format=%u depth_state_preserved=%u\n",program,count,unsigned(t.Format),t.BindFlags,t.Width,t.Height,t.SampleDesc.Count,t.SampleDesc.Quality,unsigned(dv.Format),unsigned(dd.DepthFunc));
 return records;
}
}



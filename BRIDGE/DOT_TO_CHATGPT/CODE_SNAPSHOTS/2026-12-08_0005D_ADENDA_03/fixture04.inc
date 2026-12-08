static int fixture04(const fs::path& out,const std::string& mode,const std::string& scene,bool warp){
 Surface s(true,warp,true,false);
 const char* code=R"(
struct V{float4 p:SV_Position;nointerpolation uint shape:TEXCOORD0;};
V VS(uint id:SV_VertexID){
 float2 p[3]={float2(-1,-1),float2(-1,3),float2(3,-1)};
 V o; o.p=float4(p[id%3],.5,1);o.shape=id/3;return o;
}
float4 PS(V v,uint si:SV_SampleIndex,out uint cover:SV_Coverage,out float z:SV_Depth):SV_Target{
 uint x=(uint)v.p.x-430u;
 if(x==0){cover=v.shape==0?15u:0u;z=.125+.125*si;return float4(10+30*si,20+40*si,30+50*si,255)/255.;}
 uint masks[3]={5,6,8};
 uint newMask=x==2 && v.shape==2?0u:masks[v.shape];
 cover=newMask; z=v.shape==1?(x==3?.5:.75):v.shape==2?.25:.5;
 float4 colors[3]={float4(40,70,100,255),float4(140,170,200,255),float4(220,190,20,255)};
 return colors[v.shape]/255.;
}
)";
 auto vb=qa4::compile(code,"VS","vs_5_0");auto pb=qa4::compile(code,"PS","ps_5_0");
 ComPtr<ID3D11VertexShader> vs;ComPtr<ID3D11PixelShader> ps;
 a04::hr(s.d->CreateVertexShader(vb->GetBufferPointer(),vb->GetBufferSize(),nullptr,&vs),"fixture VS");
 a04::hr(s.d->CreatePixelShader(pb->GetBufferPointer(),pb->GetBufferSize(),nullptr,&ps),"fixture PS");
 qa4::Reader reader(s.d.Get(),s.c.Get());
 std::cerr<<"[fixture] scene="<<scene<<" adapter="<<(warp?"WARP":"hardware")<<"\n";
 for(unsigned i=0;i<4;i++){
  const unsigned px=430+i,py=396;
  s.c->ClearState();s.begin(true);
  D3D11_RASTERIZER_DESC rs{};rs.FillMode=D3D11_FILL_SOLID;rs.CullMode=D3D11_CULL_NONE;rs.DepthClipEnable=TRUE;rs.MultisampleEnable=TRUE;rs.ScissorEnable=TRUE;
  ComPtr<ID3D11RasterizerState> raster;a04::hr(s.d->CreateRasterizerState(&rs,&raster),"fixture raster");
  s.c->RSSetState(raster.Get());D3D11_RECT rect{LONG(px),LONG(py),LONG(px+1),LONG(py+1)};s.c->RSSetScissorRects(1,&rect);
  D3D11_DEPTH_STENCIL_DESC depth{};depth.DepthEnable=TRUE;depth.DepthFunc=D3D11_COMPARISON_LESS_EQUAL;depth.DepthWriteMask=D3D11_DEPTH_WRITE_MASK_ALL;
  ComPtr<ID3D11DepthStencilState> dss;a04::hr(s.d->CreateDepthStencilState(&depth,&dss),"fixture depth state");
  s.c->OMSetDepthStencilState(dss.Get(),0);
  uint32_t indices[9]{0,1,2,3,4,5,6,7,8};
  if(scene=="reverse")for(unsigned j=0;j<3;j++)std::swap(indices[j],indices[j+3]);
  D3D11_BUFFER_DESC b{};b.ByteWidth=sizeof(indices);b.Usage=D3D11_USAGE_IMMUTABLE;b.BindFlags=D3D11_BIND_INDEX_BUFFER;
  D3D11_SUBRESOURCE_DATA data{indices,0,0};ComPtr<ID3D11Buffer> ib;
  a04::hr(s.d->CreateBuffer(&b,&data,&ib),"fixture indices");
  s.c->IASetIndexBuffer(ib.Get(),DXGI_FORMAT_R32_UINT,0);s.c->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
  s.c->VSSetShader(vs.Get(),nullptr,0);s.c->PSSetShader(ps.Get(),nullptr,0);
  if(scene=="separate")for(unsigned j=0;j<3;j++){s.c->DrawIndexed(3,j*3,0);std::cerr<<"[cmd] fixture DrawIndexed 3 "<<j*3<<" 0\n";}
  else{s.c->DrawIndexed(9,0,0);std::cerr<<"[cmd] fixture DrawIndexed 9 0 0\n";}
  auto name=out/("P"+std::to_string(i));
  a04::probe(s.d.Get(),s.c.Get(),s.color.Get(),s.gasDepth.Get(),reader,name,mode,px,py,
    [&]{s.resolve();},[&]{s.capture(name.string()+".before.ppm");});
  s.capture(name.string()+".ppm");
 }
 return 0;
}


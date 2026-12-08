"""Separate diagnostic on the GPU: sample-index interpolation plus procedural 1-mip texture."""
import sys,os,json
from pathlib import Path
C=Path(__file__).parent
sys.path.insert(0,str(Path(os.environ["TEMP"])/"Stadium03C-0003"))
from instrument_0003 import one, tool, sha, ED
fixture=(C/"fixture04.inc").read_text()
fixture=one(fixture,'nointerpolation uint shape:TEXCOORD0;','nointerpolation uint shape:TEXCOORD0;sample float2 uv:TEXCOORD1;')
fixture=one(fixture,'o.shape=id/3;return o;', 'o.shape=id/3; o.uv=float2((p[id%3].x+1)*450.,(1-p[id%3].y)*325.);return o;')
fixture=one(fixture,'float4 PS(V v,','Texture2D<float4> tex:register(t0);\nfloat4 PS(V v,')
fixture=one(fixture,'return colors[v.shape]/255.;','''float2 sub=EvaluateAttributeAtSample(v.uv,si)-floor(v.p.xy);
 if(any(sub<0.)||any(sub>=1.))return float4(1,0,1,1);
 return tex.Load(int3((int)(sub.x*8.+.125),(int)(sub.y*8.+.125)+8*v.shape,0));
''')
fixture=one(fixture,' qa4::Reader reader(s.d.Get(),s.c.Get());',''' uint32_t pattern[8*24];
 for(unsigned j=0;j<24;j++)for(unsigned i=0;i<8;i++){
   pattern[j*8+i]=(32+21*i)|((14+9*j)<<8)|((11+61*(j/8))<<16)|0xff000000u;
 }
 D3D11_TEXTURE2D_DESC t{};t.Width=8;t.Height=24;t.MipLevels=t.ArraySize=t.SampleDesc.Count=1;t.Format=DXGI_FORMAT_R8G8B8A8_UNORM;t.BindFlags=D3D11_BIND_SHADER_RESOURCE;
 D3D11_SUBRESOURCE_DATA init{pattern,8*4,0};ComPtr<ID3D11Texture2D> texture;
 a04::hr(s.d->CreateTexture2D(&t,&init,&texture),"fixture procedural texture");
 ComPtr<ID3D11ShaderResourceView> view;a04::hr(s.d->CreateShaderResourceView(texture.Get(),nullptr,&view),"fixture procedural SRV");
 qa4::Reader reader(s.d.Get(),s.c.Get());''')
fixture=one(fixture,'s.c->VSSetShader(vs.Get(),nullptr,0);s.c->PSSetShader(ps.Get(),nullptr,0);','s.c->VSSetShader(vs.Get(),nullptr,0);s.c->PSSetShader(ps.Get(),nullptr,0);s.c->PSSetShaderResources(0,1,view.GetAddressOf());')
o=C/"FixtureUV";o.mkdir()
(o/"fixture_uv.inc").write_text(fixture)
cpp=o/"fixture_host.cpp"
s=one((C/"Fixture/fixture_host.cpp").read_text(),'#include "fixture04.inc"','#include "fixture_uv.inc"')
cpp.write_text(s)
exe=o/"audit.exe"
tool(["-std=c++20","-O1","-municode","-I"+str(ED/"DiversePreview/scene"),"-I"+str(C),"-I"+str(C.parent/"Stadium03C-0004"),cpp,"-ld3d11","-ld3dcompiler","-ldxgi","-ldxguid","-o",exe],o)
(o/"Pin.json").write_text(json.dumps(dict(host=sha(exe),source=sha(cpp),fixture=sha(o/"fixture_uv.inc"),header=sha(C/"a04_readers.hpp"))))


"""Offline inspection: reconstruct the HLSL literals of 0005D, same compiler API/flags."""
import ctypes as w,json,re,sys,hashlib
from pathlib import Path
C=Path(__file__).parent
root=C.parent/'Stadium03C-0005D'
base_source=Path(__import__('os').environ['TEMP'])/'Stadium03C-0003/instrument_0003.py'
sys.path.insert(0,str(base_source.parent))
import instrument_0003 as b
lab=b.LAB;hd=b.HD;ed=b.ED;cont=b.CONT
parent=cont/'Campaign005A/LiveEditor004/NativeMaterialFollowup'
v=w.c_void_p
c=w.WinDLL('d3dcompiler_47.dll')
def op(p,i,proto):
 table=w.cast(p,w.POINTER(w.POINTER(v))).contents
 return proto(table[i])
def extract(code,name):
 return re.search(r'R"'+name+r'\((.*?)\)'+name+r'"',code,re.S)[1]
def main(k):
 assert json.loads((C/k/'Minimum.json').read_bytes())['one_minimal']
 P=root/f'Range-{k}/Build{k}'
 includes=(cont/'BiochaoSidecarDX11',P,ed/'GasSorted010',parent/'GasSorted010',ed/'GasShared009',parent/'GasShared009',ed/'GasVisual008',ed/'FaceAnimation_006',ed/'EyeAblation',ed/'FaceDiagnosis_005',ed/'FacePreview',ed/'GasParticleProof_005',ed/'renderer/AnimatedPreview',lab/'StadiumHD_005A_EditorLive_002/GasOpacity',ed/'renderer',lab/'StadiumHD_005A_EditorLive_003/renderer',lab/'StadiumHD_005A_GasHostJoin_001',hd/'Renderer')
 def find(h):return next(p/h for p in (P,*includes) if (p/h).is_file())
 p=P/'native_audit.cpp'
 s=p.read_text()
 m=re.search(r'static constexpr char source\[\]=R"\((.*?)\)"\s*#include "bodyd_dark_stage_embed.hpp"\s*#include "bio_shader.hpp"\s*R"\((.*?)\)";',s,re.S)
 assert m
 h1=find('bodyd_dark_stage_embed.hpp'); h2=find('bio_shader.hpp')
 raw1=h1.read_text()
 n=re.search(r'R"([^()]*)\(',raw1)[1]
 data=(m[1]+extract(raw1,n)+extract(h2.read_text(),'BIOCHAO_HLSL')+m[2]).encode()
 f=c.D3DCompile
 f.argtypes=[v,w.c_size_t,w.c_char_p,v,v,w.c_char_p,w.c_char_p,w.c_uint,w.c_uint,w.POINTER(v),w.POINTER(v)]
 blob=v();err=v()
 def bytes_out(p):
  at=op(p,3,w.WINFUNCTYPE(v,v))(p);count=op(p,4,w.WINFUNCTYPE(w.c_size_t,v))(p)
  return w.string_at(at,count)
 hr=f(data,len(data),None,None,None,b'PS_QA_Sample',b'ps_5_0',0,0,w.byref(blob),w.byref(err))
 if hr<0:raise RuntimeError(bytes_out(err).decode(errors='replace'))
 dxbc=bytes_out(blob)
 out=v()
 dis=c.D3DDisassemble; dis.argtypes=[v,w.c_size_t,w.c_uint,w.c_char_p,w.POINTER(v)]
 if dis(dxbc,len(dxbc),0,None,w.byref(out))<0:raise RuntimeError('disassemble')
 a=bytes_out(out).decode(errors='replace')
 (C/k/'PS-offline.txt').write_text(a)
 m=dict(compiled_reconstruction_sha=hashlib.sha256(dxbc).hexdigest(),shader_source_sha=hashlib.sha256(data).hexdigest(),note='Offline recompilation of same checked source and API; no runtime shader object bytecode readback',observations={q:len(re.findall(r'(?im)^\s*'+q+r'(?:_indexable)?\b',a)) for q in ('dcl_input_ps_sgv','eval_sample_index','sample','sample_l','sample_d','deriv_rtx','deriv_rty','discard_nz','discard_z')},semantic_lines=[q.strip() for q in a.splitlines() if re.search(r'(?i)primitiveid|sampleindex|primid|eval_sample_index',q)])
 (C/k/'PS-offline.json').write_text(json.dumps(m,indent=2)+'\n')
 print(m)
if __name__=='__main__':main(sys.argv[1])


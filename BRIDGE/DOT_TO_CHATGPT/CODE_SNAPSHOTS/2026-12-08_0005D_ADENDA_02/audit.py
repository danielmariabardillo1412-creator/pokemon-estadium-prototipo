"""Single DrawIndexed, staging readback, and stable primitive ordinals for 010/011."""
import os,sys,json,struct,hashlib,random,re,subprocess
from pathlib import Path
C=Path(__file__).parent
P=C.parent
prior=P/'Stadium03C-0005D'
sys.path.insert(0,str(P/'Stadium03C-0005C'))
import depth_candidate as tie
from compare_family import v
read=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
dig=lambda b:hashlib.sha256(b).hexdigest()
dex=int(sys.argv[1]);k=f'{dex:03}'
prog,count,tri,a,b,c,label,x,y,s={10:(6,2088,98,104,94,83,'3_0',430,396,3),11:(2,1038,148,86,29,27,'2_0',322,288,2)}[dex]
D=C/k;D.mkdir(exist_ok=True);tie.D=D
B=D/f'Build{k}'
baseline=read(prior/f'Focal-{k}.json')
original_form=tuple(baseline['variants']['full'][0])
asset=read(P/'Stadium-Auditoria-Origen/Entradas.json')[k]
assert sha(Path(asset['source']))==baseline['range_pins']['blender'] and sha(Path(asset['glb']))==baseline['range_pins']['glb']
old=prior/f'Range-{k}'
for path,key in [(old/f'Build{k}/audit.dll','dll'),(old/f'Build{k}/native_audit.cpp','dll_source'),(old/'Rep0-full/Host/audit.exe','host'),(old/f'Build{k}/bio_shader.hpp','shader'),(old/f'Build{k}/bio_maps.hpp','map_header')]:
 assert sha(path)==baseline['range_pins'][key],path
def build():
 src=tie.base.dll_source
 marker='            if(p.ib){c->IASetIndexBuffer(p.ib.Get(),DXGI_FORMAT_R32_UINT,0);c->DrawIndexed(p.count,0,0);}\n            else c->Draw(p.count,0);'
 hook=(C/'clone_hook.inc').read_text(encoding='utf-8-sig')
 for token,val in dict(QA_PROG=prog,QA_COUNT=count,QA_TRI=tri,QA_A=a,QA_B=b,QA_C=c).items():
  hook=re.sub(r'\b'+token+r'\b',str(val)+'u',hook)
 def patch(t):
  return tie.one(tie.one(src(t),marker,hook.rstrip()),'#include <cstdlib>','#include <cstdlib>\n#include <fstream>')
 tie.base.dll_source=patch
 tie.build(dex)
 pin=read(B/'Pin.json')
 assert pin['shader']==baseline['range_pins']['shader'] and pin['map_header']==baseline['range_pins']['map_header']
 U=(B/'native_audit.cpp').read_text();O=(old/f'Build{k}/native_audit.cpp').read_text()
 def outside(s):
  a=s.index('            if(p.ib){\n                c->IASetIndexBuffer')
  b=s.index('            if (std::getenv("PORT_HD_QA_DRAW_WITNESS"))',a)
  return s[:a].replace('#include <fstream>\n','')+s[b:]
 assert outside(U)==outside(O), 'Unexpected source changes beyond index hook'
def ready_once():
 r=subprocess.check_output(['powershell','-NoProfile','-Command',"(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory; if(Get-Process audit,'*stadion*','godot*console*','blender*' -ErrorAction SilentlyContinue){'BUSY'}"],text=True).split()
 ram=int(r[0]);vram=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).split()[0])
 util=int(subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu','--format=csv,noheader,nounits'],text=True).split()[0])
 assert ram>=2406400 and vram>=1400 and util<35 and 'BUSY' not in r, f'GPU guard: RAM {ram}, VRAM {vram}, signals {r[1:]}'
 return [ram,vram,util]
def ready():
 import time
 until=time.monotonic()+360
 while True:
  try:return ready_once()
  except AssertionError as e:
   if time.monotonic()>=until:raise
   print('Wait, '+str(e),flush=True);time.sleep(12)
def config(t):
 if isinstance(t,str):return t
 return 'keep:'+','.join(map(str,sorted(t)))
N=count//3; universe=set(range(N))
def run(t,rep):
 flag=config(t); tag=dig(flag.encode())[:16]; name=f'Run-{tag}-{rep}'
 target=D/name/f'{k}-coverage';jf=D/name/'Result.json'
 if jf.exists():
  row=read(jf)
  assert row['config']==flag and row['repetition']==rep
  return row
 if (D/name).exists():raise RuntimeError('Incomplete run; preserve and inspect '+name)
 resources=ready()
 rr=D/name/'Readback';rr.mkdir(parents=True)
 make=v.stage
 def stage(*a,**kw):
  e=make(*a,**kw)
  e.update(PORT_HD_QA_CLONE=flag,PORT_HD_QA_CLONE_OUT=str(rr))
  return e
 v.stage=stage
 try:tie.run(dex,name,'last')
 finally:v.stage=make
 rec=read(target/'Receipt.json')
 build=read(B/'Pin.json')
 assert all(rec['pins'][q]==val for q,val in build.items())
 assert all(rec['pins'][q]==baseline['range_pins'][q] for q in ('host','shader','map_header','blender','glb'))
 m=next(z for z in rec['views'] if z['label']==label)
 dr=next(d for d in m['draws'] if d['program']==prog)
 static=dict(camera={q:r for q,r in m['camera'].items() if q!='stamp'},state=dr['state'],binding=dr['binding'],idx=[dr[f] for f in ('first_index','base_vertex','index_offset','index_format','count')],order=[a['program'] for a in m['draws']])
 assert static==baseline['preflight']['state_C']
 assert [z['program'] for z in m['draws']].count(prog)==1
 log=(target/'scene.log').read_text()
 witness=[dict(q.split('=',1) for q in line.split()[1:]) for line in log.splitlines() if line.startswith('[qa-clone]')]
 assert len(witness)==4 and len({j['tick'] for j in witness})==4
 keep=(universe if flag in ('original','clone') else universe-{tri} if flag=='cut' else set(t))
 buffers=[]
 for row in witness:
  tix=row['tick']; src=(rr/f'{tix}-original.ib').read_bytes();dst=(rr/f'{tix}-bound.ib').read_bytes()
  native=struct.unpack('<'+'I'*count,src)
  assert len(src)==len(dst)==count*4 and dig(src)==baseline['index_sha256_u32']
  assert tuple(native[3*tri:3*tri+3])==(a,b,c)
  assert (row['src']==row['bound'])==(flag=='original')
  assert [int(row[q]) for q in ('program','format','offset','first','count','base','bytes','usage','flags','cpu','misc','stride','topology','side','calls')]==[prog,42,0,0,count,0,count*4,1,2,0,0,0,4,0,1]
  expect=bytearray(src)
  for i in universe-keep:
   off=i*12
   expect[off:off+12]=src[off:off+4]*3
  assert dst==expect
  for q in ('src','bound'):row.pop(q) # keep pointer relation, not addresses
  buffers.append(dict(**row,original_sha256=dig(src),clone_sha256=dig(dst),distinct_handle=flag!='original',verified_excluded_digest=dig(b''.join(src[12*i:12*i+12] for i in sorted(universe-keep)))))
 with (target/f'{label}.samples').open('rb') as h:
  h.seek(((y*900+x)*4+s)*16);*rgba,z,ox,oy=struct.unpack('<4B3f',h.read(16))
 assert [ox,oy]==read(P/'Stadium03C-0004/FixtureEvidence.json')['gpu']['reported_offsets'][s]
 form=rgba+[z,rgba[3]]
 row=dict(species=k,yaw_deg=m['yaw'],pixel=[x,y], sample_index=s,sample_offset_px=[ox,oy],sample_position_px=[x+.5+ox,y+.5+oy],config=flag,config_sha256=dig(flag.encode()),repetition=rep,utc_end=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),tuple=form,matches_full=tuple(form)==original_form,retained=sorted(keep),excluded=sorted(universe-keep),buffers=buffers,state=static,pins=rec['pins'],resources_at_launch=resources,receipt_sha256=sha(target/'Receipt.json'),scene_log_sha256=sha(target/'scene.log'))
 jf.write_text(json.dumps(row,indent=2)+'\n')
 print(k,rep,flag[:78],len(keep),form,row['matches_full'],flush=True)
 return row
def controls():
 modes=['original','clone',{tri},'cut']
 out=[]
 for rep in range(3):
  order=modes.copy();random.Random(301+dex+rep).shuffle(order)
  for m in order:out.append(run(m,rep))
 for m in modes:
  series=[q for q in out if q['config']==config(m)]
  if len({tuple(q['tuple']) for q in series})>1:
   out.extend(run(m,rep) for rep in range(3,5))
 stable=lambda m:len({tuple(q['tuple']) for q in out if q['config']==config(m)})==1
 passes=all(stable(m) for m in modes) and all(j['matches_full'] for j in out if j['config'] in ('original','clone'))
 (D/'Controls.json').write_text(json.dumps(dict(dex=dex,passes=passes,results=out),indent=2)+'\n')
 if not passes:raise RuntimeError("Controls not repeatable or clone non-neutral")
def minimize():
 assert read(D/'Controls.json')['passes']
 remain=D/'Search.json'
 saved=read(remain) if remain.exists() and os.getenv('PORT_QA_RECOVER_BEST') else []
 tests=list(saved);spent=set()
 def test(t,why):
  key=config(t)
  path=D/f'Run-{dig(key.encode())[:16]}-0/Result.json'
  if not path.exists():
   if key not in spent and len(spent)>=int(os.getenv('PORT_QA_MASK_BUDGET','48')): raise RuntimeError('new candidate-mask cap; resume from saved per-mask results')
   spent.add(key)
  r=run(t,0)
  tests.append(dict(config=key,why=why,tuple=r['tuple'],matches_full=r['matches_full']))
  (D/'Search.json').write_text(json.dumps(tests,indent=2)+'\n')
  return r['matches_full']
 # Test useful seeds, then keep complements globally available if neither is equivalent.
 active=universe-{tri}
 if test({tri},'candidate only, same ordinal'):active=set()
 elif dex==10 and test({tri,112},'geometric shortlist, two triangles'):active={112}
 elif dex==11 and test({tri,29,64,76},'shortlist of all four physical samples'):active={29,64,76}
 elif dex==11 and test({tri,26,27,29,64,65,67,76,163,172},'CPU neighbourhood 3x3 shortlist'):active={26,27,29,64,65,67,76,163,172}
 else:
  if saved:
   wins=[z for z in saved if z['matches_full']]
   if wins:
    best=min(wins,key=lambda z:z['config'].count(','))
    best_set=set(map(int,best['config'][5:].split(',')))
    assert tri in best_set and test(best_set,'resume from verified smallest known set')
    active=best_set-{tri}
  n=min(len(active),4 if saved else 2)
  while len(active)>=2:
   seq=sorted(active);groups=[set(seq[i*len(seq)//n:(i+1)*len(seq)//n]) for i in range(n)]
   reduced=False
   for group in groups:
    for trial,why in ((active-group,'remove group'),(group,'retain only group')):
     if trial==active:continue
     if test(trial|{tri},why):
      active=trial;n=max(2,n-1);reduced=True; break
    if reduced:break
   if not reduced:
    if n==len(active):break
    n=min(len(active),2*n)
 # Check all single deletions, including removal of candidate. Never claim irreducible otherwise.
 final=active|{tri}
 critical=[final]+[final-{t} for t in sorted(final)]
 l=[]
 for rep in range(3):
  order=critical.copy();random.Random(322+dex+rep).shuffle(order)
  l.extend(run(t,rep) for t in order)
 for t in critical:
  if len({tuple(v['tuple']) for v in l if v['config']==config(t)})>1:l.extend(run(t,rep) for rep in range(3,5))
 valid=all(q['matches_full']==(q['config']==config(final)) for q in l)
 (D/'Minimum.json').write_text(json.dumps(dict(dex=dex,retained=sorted(final),one_minimal=valid,critical=l),indent=2)+'\n')
if __name__=='__main__': {'build':build,'controls':controls,'smoke':lambda:run('original',0),'minimize':minimize}[sys.argv[2]]()









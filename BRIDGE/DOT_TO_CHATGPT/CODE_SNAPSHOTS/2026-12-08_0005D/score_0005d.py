"""Verify focal samples, state receipts and exact DrawIndexed partitions."""
import hashlib,json,re,struct,sys,random
from pathlib import Path
C=Path(__file__).parent
P=C.parent
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def compare(d):
 k=f'{d:03}'; label,x,y,s,prog,cand,alt={10:('3_0',430,396,3,6,98,108),11:('2_0',322,288,2,2,148,76)}[d]
 runB=P/f'Stadium03C-0005B/MRT-{k}/{k}-coverage'
 runC=P/f'Stadium03C-0005C/IndexOmission/Full/{k}-coverage'
 def pull(path):
  r=read(path/'Receipt.json');v=next(z for z in r['views'] if z['label']==label)
  dr=next(z for z in v['draws'] if z['program']==prog)
  return r,v,dr
 def static(v,dr):
  clean=lambda q:{k:v for k,v in q.items() if k not in ('stamp',)}
  return dict(camera=clean(v['camera']), state=dr['state'],binding=dr['binding'],idx=[dr[f] for f in ('first_index','base_vertex','index_offset','index_format','count')],order=[a['program'] for a in v['draws']])
 b,vb,db=pull(runB);c,vc,dc=pull(runC)
 pre=dict(pins_B=b['pins'],pins_C=c['pins'],changed_pin_keys=sorted(k for k in set(b['pins'])|set(c['pins']) if b['pins'].get(k)!=c['pins'].get(k)),format_B=b['format'],format_C=c['format'],state_B=static(vb,db),state_C=static(vc,dc),certified_identical_state=static(vb,db)==static(vc,dc))
 assert all(b['pins'][k]==c['pins'][k] for k in ('glb','blender','map_header'))
 atlas=read(P/'Stadium-Auditoria-Origen/Entradas.json')[k]; gpath=Path(atlas['glb'])
 assert sha(gpath)==c['pins']['glb'] and sha(atlas['source'])==c['pins']['blender']
 buf=gpath.read_bytes(); jn=struct.unpack_from('<I',buf,12)[0]; gl=json.loads(buf[20:20+jn]); raw=buf[28+jn:]
 ex=next(z for z in vc['expected'] if z['program']==prog)
 index=gl['accessors'][ex['accessor']]; bv=gl['bufferViews'][index['bufferView']]
 assert index['type']=='SCALAR' and 'sparse' not in index and index['count']==dc['count']
 rep={5125:'I',5123:'H',5121:'B'}[index['componentType']]
 idx=list(struct.unpack_from('<'+rep*index['count'],raw,bv.get('byteOffset',0)+index.get('byteOffset',0)))
 # Native auditor uploads accessor indices as uint32 (validate the source and draw format).
 indexhash=hashlib.sha256(struct.pack('<'+'I'*len(idx),*idx)).hexdigest()
 D=C/f'Range-{k}'; basepins=None; template=None; rows=[]
 names=['full']+[f'{mode}:{i}' for i in (cand,alt) for mode in ('split','only','cut')]
 for r in range(5):
  curr=names.copy();random.Random(50100+d+r).shuffle(curr)
  for m in curr:
   fd=D/(f'Rep{r}-'+m.replace(':','-'))/f'{k}-coverage'
   if not (fd/'Receipt.json').exists():continue
   rect,v,dr=pull(fd)
   assert sha(fd/'scene.log')==rect['log_sha256']
   st=static(v,dr)
   if basepins is None:basepins=rect['pins'];template=st
   assert rect['pins']==basepins and st==template and st==pre['state_C']
   assert sha(fd.parent/'Host/audit.exe')==basepins['host']
   assert sha(fd.parent/f'Build{k}/audit.dll')==basepins['dll']
   with (fd/f'{label}.samples').open('rb') as h:
    h.seek(((y*900+x)*4+s)*16);*rgba,z,ox,oy=struct.unpack('<4B3f',h.read(16))
   assert [ox,oy]==read(P/'Stadium03C-0004/FixtureEvidence.json')['gpu']['reported_offsets'][s]
   commands=re.findall(r'\[qa-index\] epoch=(\d+) program=(\d+) skip=(\d+) solo=(\d+) tri=(\d+) idx=(\d+) count=(\d+)',(fd/'scene.log').read_text())
   if m=='full': assert not commands;ranges=[[0,len(idx),0]]
   else:
    mode,t=m.split(':');t=int(t);at=t*3
    assert len(commands)==4 and all(tuple(map(int,q[1:]))==(prog,int(mode=='cut'),int(mode=='only'),t,at,len(idx)) for q in commands)
    assert sum(int(q[0])==v['tick'] for q in commands)==1
    ranges=([[0,at,0]] if mode!='only' else [])+([[at,3,0]] if mode!='cut' else [])+([[at+3,len(idx)-at-3,0]] if mode!='only' else [])
    seq=[a for f,n,b in ranges for a in range(f,f+n)]
    assert len(seq)==len(set(seq)) and seq==({'split':list(range(len(idx))),'only':list(range(at,at+3)),'cut':list(range(at))+list(range(at+3,len(idx)))}[mode])
   rows.append(dict(rep=r,mode=m,effective_ranges_first_count_base=ranges,rgba=rgba,depth=z,alpha_coverage=rgba[3],covered_from_depth=z<1,offset_px=[ox,oy],receipt_sha=sha(fd/'Receipt.json'),scene_log_sha=rect['log_sha256'],sample_buffer_sha=sha(fd/f'{label}.samples')))
 variants={m:sorted(set(tuple(z['rgba'])+(z['depth'],z['alpha_coverage']) for z in rows if z['mode']==m)) for m in names}
 counts={m:sum(z['mode']==m for z in rows) for m in names}
 out=dict(dex=d,label=label,yaw_deg=vc['yaw'],pixel_xy_from_top_left=[x,y],sample_index=s,units='RGBA UNORM8; D32 z [0,1]; offsets px, ranges in uint32 indices.',preflight=pre,range_pins=basepins,index_sha256_u32=indexhash,index_count=len(idx),compare_count=counts,variants=variants,runs=rows,needs5=any(len(v)>1 for v in variants.values()))
 (C/f'Focal-{k}.json').write_text(json.dumps(out,indent=2)+'\n')
 print(k,counts,variants)
if __name__=='__main__':compare(int(sys.argv[1]))

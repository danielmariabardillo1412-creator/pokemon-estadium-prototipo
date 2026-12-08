"""Audit projected coverage and texture input for the focal draws; approximate fit from text log."""
import hashlib,json,re,struct,sys
from pathlib import Path
import numpy as np
from score_0005d import sha,read,P,C
sys.path.insert(0,str(P/'Stadium03C-0005'))
from join_texture_trace_0005 import calc
def run(d):
 k=f'{d:03}';rec=read(C/f'Focal-{k}.json')
 x,y=rec['pixel_xy_from_top_left'];sid=rec['sample_index']
 offs=read(P/'Stadium03C-0004/FixtureEvidence.json')['gpu']['reported_offsets'][sid]
 q=np.array([x+.5+offs[0],y+.5+offs[1]])
 stem=P/f'Stadium03C-0005C/IndexOmission/Full/{k}-coverage'
 gpath=Path(read(P/'Stadium-Auditoria-Origen/Entradas.json')[k]['glb']);assert sha(gpath)==rec['preflight']['pins_C']['glb']
 b=gpath.read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);data=b[28+n:]
 def acc(i):
  a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]
  typ=np.dtype({5125:'<u4',5123:'<u2',5121:'u1',5126:'<f4'}[a['componentType']])
  w={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
  return np.ndarray((a['count'],w),dtype=typ,buffer=data,offset=bv.get('byteOffset',0)+a.get('byteOffset',0),strides=(bv.get('byteStride',typ.itemsize*w),typ.itemsize))
 r=read(stem/'Receipt.json')
 view=next(z for z in r['views'] if z['label']==rec['label'])
 base=C/f'Range-{k}/Build{k}'
 header=base/'bio_maps.hpp'
 assert sha(header)==rec['range_pins']['map_header']
 log=(stem/'scene.log').read_text()
 fit=re.search(r'stock_origin=([^,]+),([^,]+),([^ ]+) stock_scale=([^ ]+)',log)
 pivot=np.array([float(i) for i in fit.groups()[:3]])
 out=[]
 atlas={}
 for ex in view['expected']:
  dr=next(v for v in view['draws'] if v['program']==ex['program'])
  prim=g['meshes'][ex['mesh']]['primitives'][ex['primitive']]
  attr=prim['attributes'];pos=acc(attr['POSITION']).astype(float);uv=acc(attr['TEXCOORD_0']).astype(float)
  idx=acc(prim['indices']).reshape(-1,3)
  proj=np.c_[(pos-pivot)*float(fit[4]),np.ones(len(pos))]@np.asarray(dr['binding']['shader_matrix']).reshape(4,4)
  proj[:,2]=(proj[:,2]+proj[:,3])*.5
  ndc=proj[:,:3]/proj[:,3:]
  screen=np.stack(((ndc[:,0]+1)*450,(1-ndc[:,1])*325),axis=-1)
  hit=[]; nominees={10:{6:{98,108}},11:{2:{148,76}}}[d].get(ex['program'],set())
  tex=re.search(rf'case {ex["program"]}: \{{\s*BioMap\(0,"([a-f0-9]{{64}})",(\d+),(\d+),1,0,0\);',header.read_text())
  if tex:
   texpath=base/'raw'/(tex[1]+'.rgba')
   assert sha(texpath)==tex[1]
   ar=np.memmap(texpath,mode='r',dtype='u1',shape=(int(tex[3]),int(tex[2]),4))
  for i,t in enumerate(idx):
   pts=screen[t]; D=np.column_stack((pts[1]-pts[0],pts[2]-pts[0]))
   if abs(np.linalg.det(D))<1e-10:continue
   bary=lambda q: np.r_[1-sum(w:=np.linalg.solve(D,q-pts[0])),w]
   raw=bary(q)
   is_candidate=i in nominees
   if min(raw)<-.03 and not is_candidate:continue
   pp=raw/proj[t,3];pp/=sum(pp)
   eff=pp@uv[t]
   def transform(uv):
    u,v=uv
    return [1-abs((u*2+(1.5 if ex['material_name']=='Eye' else 0))%2-1),float(v)]
   qq=transform(eff)
   center=bary(np.array([x+.5,y+.5]));cw=center/proj[t,3];cw/=sum(cw)
   cq=transform(cw@uv[t])
   hit.append(dict(tri=i,indices=t.tolist(),nominee=is_candidate,linear=raw.tolist(),perspective=pp.tolist(),sample_uv=qq,center_uv=cq,depth=float(raw@ndc[t,2]),cpu_point_calc=calc(ar,np.asarray(qq)) if tex else None,cpu_center_calc=calc(ar,np.asarray(cq)) if tex else None,point_model_inside=bool(min(raw)>=0)))
  if hit:out.append(dict(program=ex['program'],material=ex['material_name'],candidates=hit,sampler=dr['state']['srv_sampler_slots'][0],atlas_sha=tex[1] if tex else None))
 data=dict(dex=d,label=rec['label'],yaw_deg=view['yaw'],pixel=[x,y],sample=sid,exact_sample_xy=q.tolist(),units='px from top-left, interpolated normalized UV, D32 depth, RGBA UNORM8',limitation='Float32 fit rounded in text receipt; no rasterizer subpixel snapping/edge rule or exact skin palette. Texture predictions are pre-material output.',draws=out)
 (C/f'PointCPU-{k}.json').write_text(json.dumps(data,indent=2)+'\n')
 for row in out:print(k,row['program'],[(t['tri'],t['point_model_inside'],[round(x,6) for x in t['sample_uv']],t['cpu_point_calc']['interpolate_before_decode'] if t['cpu_point_calc'] else None,t['cpu_center_calc']['interpolate_before_decode'] if t['cpu_center_calc'] else None) for t in row['candidates']])
if __name__=='__main__':run(int(sys.argv[1]))

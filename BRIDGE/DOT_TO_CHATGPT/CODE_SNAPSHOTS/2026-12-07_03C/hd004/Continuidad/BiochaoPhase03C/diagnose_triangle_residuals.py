"""Offline check of exported triangle XYZ+UV precision; not a runtime dependency."""
import hashlib,json,struct,sys
from pathlib import Path
import numpy as np
from itertools import permutations
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
orders=np.array(list(permutations(range(3))))
def meshparity(a,b,tol):
 a=a.reshape(-1,3,5);b=b.reshape(-1,3,5)
 rows=[];cols=[];res=[]
 for i,js in enumerate(cKDTree(b.mean(1)).query_ball_point(a.mean(1),tol,p=np.inf)):
  if not js:continue
  dist=np.abs(a[i]-b[np.array(js)[:,None,None],orders[None,:,:]]).max(axis=(-1,-2)).min(axis=-1)
  for j,delta in zip(js,dist):
   if delta<=tol:rows.append(i);cols.append(j);res.append(float(delta))
 ed=coo_matrix((np.ones(len(rows),dtype='i1'),(rows,cols)),shape=(len(a),len(b))).tocsr()
 matching=maximum_bipartite_matching(ed,perm_type='column')
 return dict(source=len(a),carrier=len(b),matched=int((matching>=0).sum()),max_admissible_edge_residual=max(res,default=None),ambiguous_source_faces=int((np.diff(ed.indptr)>1).sum()))
from scipy.spatial import cKDTree
root=Path(sys.argv[1])
out=[]
for d in (map(int,sys.argv[2:]) if len(sys.argv)>2 else (3,10,11,17,25,26,45,77,78)):
 doc=json.loads((root/'ChannelDiagnosis'/f'{d:03}.json').read_text(encoding='utf-8-sig'))
 mdir=root.parent/'Phase03'/'Models'/f'{d:03}'
 model=Path(json.loads((mdir/'Result.json').read_text(encoding='utf-8-sig'))['folder'])
 sidecar=json.loads((model/'MaterialSidecar.json').read_text(encoding='utf-8-sig'))
 assert sidecar['source_sha256']==doc['source_sha']
 blob=(model/'Asset.glb').read_bytes()
 carrier_sha=hashlib.sha256(blob).hexdigest()
 size=struct.unpack_from('<I',blob,12)[0]
 g=json.loads(blob[20:20+size])
 def acc(n):
  a=g['accessors'][n]; v=g['bufferViews'][a['bufferView']]
  assert v['buffer']==0 and not a.get('sparse') and not a.get('normalized')
  dtype={5121:'<u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  N={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
  step=np.dtype(dtype).itemsize
  return np.ndarray((a['count'],N),dtype,buffer=blob,offset=28+size+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',step*N),step)).astype('f8')
 for n in g['nodes']:
  if 'mesh' not in n or n.get('name') not in doc['objects']:continue
  name=n['name']
  mesh=doc['objects'][name]['original']
  layers=[(name,l) for name,l in mesh['layers'].items() if l['active_render']]
  if len(layers)!=1:continue
  lname,l=layers[0]
  P=np.array(mesh['world'])[:,[0,2,1]]*[1,1,-1]
  U=np.array(l['coordinates'])*[1,-1]+[0,1]
  idx=np.array(mesh['triangles']); loops=np.array(l['triangle_loops'])
  for p in g['meshes'][n['mesh']]['primitives']:
   if p.get('mode',4)!=4 or 'TEXCOORD_0' not in p['attributes']:continue
   mat=g['materials'][p['material']]['name']
   mask=np.array(mesh['materials'])==mat
   if not mask.any():continue
   ref=np.column_stack((P[idx[mask].ravel()],U[loops[mask].ravel()]))
   A=p['attributes']
   i=acc(p['indices']).astype('int64').ravel() if 'indices'in p else np.arange(len(acc(A['POSITION'])))
   dst=np.column_stack((acc(A['POSITION'])[i],acc(A['TEXCOORD_0'])[i]))
   def metric(X,Y):
    dd=cKDTree(Y).query(X,p=np.inf)[0]
    return [int((dd>1e-6).sum()),int((dd>1e-5).sum()),float(dd.max())]
   vals=[metric(ref,dst),metric(dst,ref)]
   out.append(dict(dex=d,source_sha256=doc['source_sha'],carrier_sha256=carrier_sha,obj=name,mat=mat,layer=lname,components='XYZUV',source_corners=len(ref),carrier_corners=len(dst),source_to_glb=vals[0],glb_to_source=vals[1],thresholds=[1e-6,1e-5],round_only=all(x[1]==0 for x in vals), topology_1e6=meshparity(ref,dst,1e-6), topology_1e5=meshparity(ref,dst,1e-5)))
print(json.dumps({'scope':'XYZUV corner diagnostic and bijection of triangle multisets ignoring winding; no visual approval', 'primitives':out},indent=2,allow_nan=False))

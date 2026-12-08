"""Adenda 07 / C: focal Eye interpolation, read-only CPU vs held same-draw telemetry."""
import hashlib
import itertools
import json
import re
import struct
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parents[2]
A06 = P / "Stadium03C-0005D-Adenda06"
W, H = 900, 650
K = 256
read = lambda f: json.loads(f.read_bytes())
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
is_point = lambda r: (r['x'], r['y'], r['sample']) == (322, 290, 1)
verified = read(A06 / "GPU-Verified.json")
traces = [g for g in verified if g['species'] == '011' and g['instrumented']]
assert len(traces) == 3 and all(all(g['baseline_state_checks'].values()) for g in traces)
assert all(g['color_resource'] == {'width': W, 'height': H, 'format': 28, 'samples': 4, 'quality': 0, 'bind': 40} for g in traces)
records = [next(r for r in g['records'] if is_point(r)) for g in traces]
assert records[0] == records[1] == records[2]
gpu = records[0]
tri_id, program, sid, cov = map(int, gpu['side']['id'])
assert (tri_id, program, sid, cov) == (27, 2, 1, 2)
xy = np.array([gpu['x'], gpu['y']], float) + .5 + gpu['offset']
assert xy.tolist() == [322.875, 290.375]
gp_raw = np.array(gpu['side']['uv'][2:])
gp_map = np.array(gpu['side']['uv'][:2])

# Immutable observation: actual bound matrix and the printed pre-fit parameters.
lg = A06 / '011-MRT-0' / 'scene.log'
assert sha(lg) == traces[0]['pins']['log_sha']
log = lg.read_text()
fit = re.search(r'stock_origin=([^ ,]+),([^ ,]+),([^ ,]+) stock_scale=([^ ]+)', log)
pv = np.array(fit.groups()[:3], float)
st = float(fit[4])
bound = next(x for x in log.splitlines() if x.startswith('[qa-bound]') and 'primitive=1 ' in x)
mat = np.array(bound.split()[-16:], float).reshape(4,4)
assert 'viewport=0,0,900,650,0,1 scissor=0,0,900,650' in bound
assert traces[0]['pins']['dll']['original']['programs']['Eye'] == 2

source = read(A06 / "Blender-Point-011.json")
hit = next(z for z in source['samples'] if is_point(z))
assert hit['physical_xy'] == xy.tolist() and hit['hit']['material'] == 'Eye' and hit['hit']['face'] == 3399
plan = read(P / 'Stadium03C-0004' / 'RefPlan-011.json')
gpath = Path(read(P / 'Stadium-Auditoria-Origen/Entradas.json')['011']['glb'])
assert sha(gpath) == traces[0]['pins']['dll']['original']['glb']
assert plan['source_sha256'] == source['source_sha'] == traces[0]['pins']['dll']['original']['blender'] == sha(Path(plan['source']))

# Read only the pinned GLB, resolving local Eye draw index and corners.
b = gpath.read_bytes()
n = struct.unpack_from('<I', b, 12)[0]
g = json.loads(b[20:20+n])
data = b[28+n:]
def acc(i):
    a = g['accessors'][i]
    v = g['bufferViews'][a['bufferView']]
    dt = np.dtype({5125:'<u4',5123:'<u2',5121:'u1',5126:'<f4'}[a['componentType']])
    w = {'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
    return np.ndarray((a['count'],w),dtype=dt,buffer=data,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dt.itemsize*w),dt.itemsize))
g1 = g['meshes'][0]['primitives'][1]
assert g['materials'][g1['material']]['name'] == 'Eye'
ix = acc(g1['indices']).reshape(-1,3)[tri_id]
pos = acc(g1['attributes']['POSITION'])[ix].astype(float)
tex = acc(g1['attributes']['TEXCOORD_0'])[ix].astype(float)
xyz = np.asarray(hit['hit']['corner_positions_source'])
bu = np.asarray(hit['hit']['uv_sets']['Attribute'][1])
bgu = bu*[1,-1]+[0,1]
dxyz = xyz[:,[0,2,1]]*[1,1,-1]
matches = [list(m) for m in itertools.permutations(range(3)) if np.array_equal(dxyz[list(m)],pos)]
assert len(matches) == 1
order, = matches
assert np.array_equal(tex,bgu[order])

# Pure double-precision ray and perspective interpolation. Logged parameters
# reconstruct clip positions but are not a post-VS hardware capture.
camera = source['camera']
def conv(v): return np.array(v)[[0,2,1]]*[1,-1,1]
forward = conv(camera['look'])
forward /= np.linalg.norm(forward)
right = np.cross(forward,[0,0,1])
right /= np.linalg.norm(right)
up = np.cross(right,forward)
t = np.tan(np.deg2rad(21))
ray = forward + ((2*xy[0]/W-1)*t*W/H)*right + ((1-2*xy[1]/H)*t)*up
m = np.column_stack((xyz[1]-xyz[0],xyz[2]-xyz[0],-ray))
pr = np.linalg.solve(m,conv(camera['eye'])-xyz[0])
b64 = np.r_[1-sum(pr[:2]),pr[:2]]
proj = np.c_[(pos-pv)*st,np.ones(len(pos))] @ mat
w = proj[:,3]
ndc = proj[:,:2]/w[:,None]
screen = np.column_stack(((ndc[:,0]+1)*W/2,(1-ndc[:,1])*H/2))

def calc(s):
    d=np.column_stack((s[1]-s[0],s[2]-s[0]))
    q=np.linalg.solve(d,xy-s[0])
    lin=np.r_[1-sum(q),q]
    per=lin/w
    per/=sum(per)
    return lin,per
byte_stage = read(A06/'Results-By-Sample.json')
recorded = next(z for z in byte_stage['011']['rows'] if is_point(z['point']))
source_bary_recorded=np.asarray(hit['hit']['barycentric'])
source_uv_recorded = source_bary_recorded @ bgu
groups = read(A06/'Groups-011.json')
nodes = groups['Eye']['Group.001']['nodes']
mapping = next(n['inputs'] for n in nodes.values() if n['type']=='MAPPING')
trans = {n[0]:n[2] for n in mapping}
assert trans == {'Location':[1.5,0.0,0.0], 'Rotation':[0.0,0.0,0.0], 'Scale':[2.0,1.0,1.0]}
assert any(n.get('operation')=='PINGPONG' for n in nodes.values())
def eff(u):
    v=np.asarray(u)*[2,1]+[1.5,0]
    return np.array([1-abs(v[0]%2-1),v[1]])
def entry(u, p=None, linear=None):
    e=eff(u)
    q={'raw_glb_convention':u.tolist(),'effective_sampler_uv':e.tolist(),'raw_delta_vs_gpu':(u-gp_raw).tolist(),'effective_delta_vs_gpu':(e-gp_map).tolist()}
    if p is not None: q['perspective_weights']=p.tolist()
    if linear is not None:q['linear_weights']=linear.tolist()
    return q
variants = {}
for k in (None,128,256,512):
    loc = screen if k is None else np.rint(screen*k)/k
    linear,per=calc(loc)
    variants[str(k)]=entry(per@tex,per,linear)
assert np.max(np.abs(variants['256']['raw_delta_vs_gpu'])) < 1e-7
assert np.max(np.abs(variants['256']['effective_delta_vs_gpu'])) < 1e-7
assert np.max(np.abs(variants['None']['raw_delta_vs_gpu'])) > 1e-4
assert np.max(np.abs(eff(gp_raw)-gp_map)) < 1e-7
assert np.max(np.abs((b64@bgu)-(calc(screen)[1]@tex))) < 1e-6

out = {
    'status':'PASS', 'point':{'dex':'011','yaw':135,'pixel':[322,290],'sample':1,'physical_xy':xy.tolist(),'triangle_local_draw_id':tri_id,'source_face':hit['hit']['face']},
    'class':'RASTER_SUBPIXEL_INTERPOLATION', 'gpu_measured':{'raw':gp_raw.tolist(),'effective':gp_map.tolist(),'replicas_reused':3},
    'mapping':{'original_node_mapping':trans,'operation':'PINGPONG X with period 1','mapped_gpu_raw_matches_capture':eff(gp_raw).tolist()},
    'source_corner_uv_blender':bu[order].tolist(), 'source_corner_uv_after_v_conversion':bgu[order].tolist(),'glb_corner_uv':tex.tolist(),
    'corner_and_vertices_match_exact':True, 'corner_glb_triplet':ix.tolist(), 'source_loop_ids':[hit['hit']['loops'][i] for i in order],
    'source_reference_barycentric_observed':entry(source_uv_recorded,source_bary_recorded[order]),
    'source_reference_float64_same_ray':entry(b64@bgu,b64[order]),
    'reconstructed_viewport_px':screen.tolist(),'reconstructed_snapped_viewport_px':(np.rint(screen*K)/K).tolist(),
    'models':variants,
    'derived_percent_of_effective_u_shift_due_to_snapping':float(100*(variants['256']['effective_sampler_uv'][0]-variants['None']['effective_sampler_uv'][0])/(gp_map[0]-recorded['source_UV_effective'][0])),
    'pinned_inputs_sha256':{'glb':sha(gpath),'blend':plan['source_sha256'],'scene_log':sha(lg),'verified_gpu06':sha(A06/'GPU-Verified.json'),'groups06':sha(A06/'Groups-011.json'),'blender_ray06':sha(A06/'Blender-Point-011.json')},
    'limitations':['CPU reconstruction from same-draw bound matrix and printed stock fitting parameters; no new GPU or post-VS capture.',
                   'GPU barycentrics were not read directly. Only the UV at the specified sample was observed on the GPU.',
                   'This establishes the primary cause of the focal UV displacement, not a global recommendation.'],
    'spec':'https://microsoft.github.io/DirectX-Specs/d3d/archive/D3D11_3_FunctionalSpec.htm#RasterizationRules'
}
print(json.dumps(out, indent=2))

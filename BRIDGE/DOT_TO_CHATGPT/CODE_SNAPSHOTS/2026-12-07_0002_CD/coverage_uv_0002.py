"""Isolated bidirectional coverage audit of portable GLB triangle/corner witnesses.

Compares source scene-space bind vertices in the exporter basis (X,Z,-Y)
for the skinned carrier contract. Non-skinned transformed GLB not certified.
Only UV channels with explicit provenance can earn coverage.
"""
import argparse
from collections import Counter
import hashlib
from itertools import permutations
import json
from pathlib import Path
import struct
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from scipy.spatial import cKDTree

TOLERANCE = 1e-6
ORDERS = np.array(list(permutations(range(3))))
CYCLIC = np.array([(0,1,2),(1,2,0),(2,0,1)])


class Failure(ValueError):
    def __init__(self,status,reason):
        super().__init__(reason)
        self.status=status


def check(ok,status,reason):
    if not ok:
        raise Failure(status,reason)


def read(path):
    return json.loads(path.read_bytes())


def glb(blob):
    check(len(blob)>=28 and struct.unpack_from("<4sII",blob)==(b"glTF",2,len(blob)),
          "unsupported_accessor","invalid GLB header")
    j, tag=struct.unpack_from("<I4s",blob,12)
    check(j%4==0 and 28+j<=len(blob) and tag==b"JSON","unsupported_accessor","invalid JSON chunk")
    g=json.loads(blob[20:20+j])
    n, tag=struct.unpack_from("<I4s",blob,20+j)
    check(tag==b"BIN\0" and j+n+28==len(blob) and n%4==0,"unsupported_accessor","invalid BIN chunk")
    return g,memoryview(blob)[28+j:]


def indexed(seq,i,label):
    check(type(i) is int and 0<=i<len(seq),"invalid_index","invalid "+label+" index")
    return seq[i]


def acc(g, data, n, semantic):
    a=indexed(g.get("accessors",[]),n,"accessor")
    check("sparse" not in a and not a.get("normalized"),"unsupported_accessor","sparse/normalized")
    v=indexed(g.get("bufferViews",[]),a.get("bufferView"),"bufferView")
    check(v.get("buffer")==0 and len(g.get("buffers",[]))==1 and
          "uri" not in g["buffers"][0],"unsupported_accessor","external/multiple buffers")
    dtype={5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}.get(a.get("componentType"))
    kind=a.get("type")
    check((semantic=="indices" and dtype in ("u1","<u2","<u4") and kind=="SCALAR") or
          (semantic=="POSITION" and dtype=="<f4" and kind=="VEC3") or
          (semantic.startswith("TEXCOORD_") and dtype=="<f4" and kind=="VEC2"),
          "unsupported_accessor","component type/width for "+semantic)
    width={"SCALAR":1,"VEC2":2,"VEC3":3}[kind]
    step=np.dtype(dtype).itemsize
    size=width*step
    start,bo,nbytes,cap,count,stride=(v.get("byteOffset",0),a.get("byteOffset",0),
        v.get("byteLength"),g["buffers"][0].get("byteLength"),a.get("count"),v.get("byteStride",size))
    check(all(type(x) is int for x in (start,bo,nbytes,cap,count,stride)) and
          0<=start<=start+nbytes<=cap<=len(data)<=cap+3 and 0<=bo and count>0 and
          not bo%step and not (start+bo)%step and stride>=size and not stride%step and
          ("byteStride" not in v or semantic!="indices" and 4<=stride<=252 and stride%4==0)
          and bo+stride*(count-1)+size<=nbytes,
          "unsupported_accessor","offset/stride/count exceeds authorized view")
    vals=np.ndarray((count,width),np.dtype(dtype),buffer=data,offset=start+bo,strides=(stride,step))
    check(np.isfinite(vals).all(),"unsupported_accessor","nonfinite accessor")
    return vals


def matching(a,b):
    # A perfect bipartite matching proves equal multiplicities. Multiple
    # admissible neighbors are reported conservatively as ambiguous, even
    # where mathematical uniqueness could be proved with a second algorithm.
    if not len(a) or not len(b):
        return dict(matched=0,winding_matched=0,ambiguous_source_faces=0,
                    ambiguous_carrier_faces=0,max_admissible_residual=None)
    rows, cols, fwd_rows, fwd_cols, residual = [],[],[],[],[]
    for i,js in enumerate(cKDTree(b.mean(1)).query_ball_point(a.mean(1),TOLERANCE,p=np.inf)):
        if not js:
            continue
        z=b[np.array(js)[:,None,None],ORDERS[None,:,:]]
        dist=np.abs(a[i]-z).max(axis=(-1,-2)).min(axis=-1)
        z=b[np.array(js)[:,None,None],CYCLIC[None,:,:]]
        cyclic=np.abs(a[i]-z).max(axis=(-1,-2)).min(axis=-1)
        for j,d,w in zip(js,dist,cyclic,strict=True):
            if d<=TOLERANCE:
                rows.append(i);cols.append(j);residual.append(float(d))
            if w<=TOLERANCE:
                fwd_rows.append(i);fwd_cols.append(j)
    def graph(r,c):
        return coo_matrix((np.ones(len(r),dtype="u1"),(r,c)),shape=(len(a),len(b))).tocsr()
    def cardinality(e):
        return int((maximum_bipartite_matching(e,perm_type="column")>=0).sum())
    e=graph(rows,cols)
    return dict(matched=cardinality(e),winding_matched=cardinality(graph(fwd_rows,fwd_cols)),
                ambiguous_source_faces=int((np.diff(e.indptr)>1).sum()),
                ambiguous_carrier_faces=int((np.diff(e.tocsc().indptr)>1).sum()),
                max_admissible_residual=max(residual,default=None))


def reachable(g):
    counts=Counter()
    def visit(i, stack):
        node=indexed(g["nodes"],i,"node")
        check(i not in stack,"duplicate_glb_node","cycle in default scene")
        counts[i]+=1
        if counts[i]==1:
            for j in node.get("children",[]):
                visit(j,stack|{i})
    for i in indexed(g["scenes"],g.get("scene",0),"default scene").get("nodes",[]):
        visit(i,set())
    return counts


def audit(witness,g,data,channel_binding=None,discover=False):
    rows=[]
    def add(status,level,**kw):
        rows.append(dict(status=status,level=level,**kw))
    source=witness["objects"]
    names=Counter(n.get("name") for n in g["nodes"] if "mesh" in n)
    scene_rows=reachable(g)
    found=set()
    expected_triangles=sum(len(obj["original"]["triangles"]) for obj in source.values())
    for i,n in enumerate(g["nodes"]):
        if "mesh" not in n:
            continue
        name=n.get("name")
        key=dict(object=name,node=i,mesh=n["mesh"])
        if not scene_rows[i]:
            add("explicitly_excluded","object",**key,reason="outside default scene")
            continue
        if name in source:
            found.add(name)
        try:
            check(names[name]==1 and scene_rows[i]==1,"duplicate_glb_node","non-unique instance")
            check(name in source,"missing_in_source_witness","object not in source")
            obj=source[name]["original"]
            mesh=indexed(g["meshes"],n["mesh"],"mesh")
            mats=Counter(obj["materials"])
            check(len(obj["materials"])==len(obj["triangles"]),"material_assignment_mismatch","source triangle table size")
            ps=mesh["primitives"]
            assigned=Counter(indexed(g["materials"],p.get("material"),"material")["name"] for p in ps)
            if set(assigned)!=set(mats):
                add("material_assignment_mismatch","object",**key,expected=sorted(mats),
                    actual=sorted(assigned))
            if len(ps)!=len(mats) or any(v!=1 for v in assigned.values()):
                add("primitive_count_mismatch","object",**key,expected_groups=len(mats),
                    actual_primitives=len(ps))
            add("matched","object_identity",**key,source_triangles=sum(mats.values()),
                material_groups=len(mats),carrier_primitives=len(ps))
            for j,p in enumerate(ps):
                material=indexed(g["materials"],p.get("material"),"material")["name"]
                sub=dict(**key,primitive=j,material=material,source_triangles=mats[material])
                try:
                    check(p.get("mode",4)==4,"unsupported_topology","not TRIANGLES")
                    check(material in mats and assigned[material]==1,
                          "material_assignment_mismatch","no one-to-one material primitive")
                    attributes=p["attributes"]
                    authored=obj["layers"]
                    implicit=[k for k,l in authored.items() if l["active_render"]]
                    binding=(channel_binding or {}).get(name,{}).get(material)
                    if binding is None and not discover:
                        check(len(authored)==1 and len(implicit)==1,
                              "uv_channel_not_verified","multi/unknown UV binding")
                        binding={"TEXCOORD_0":implicit[0]}
                    check("skin" in n,"coordinate_space_mismatch","no certified non-skinned transform contract")
                    xyz=np.array(obj["world"],dtype=float)[:,[0,2,1]]*[1,1,-1]
                    t=np.array(obj["triangles"],dtype=np.int64)
                    check(t.shape==(len(obj["materials"]),3) and np.all(t>=0) and np.all(t<len(xyz)),
                          "invalid_index","source vertex outside range")
                    mask=np.array(obj["materials"])==material
                    pos=acc(g,data,attributes.get("POSITION"),"POSITION")
                    ids=(acc(g,data,p["indices"],"indices").ravel().astype("i8")
                         if "indices" in p else np.arange(len(pos)))
                    check(len(ids)%3==0,"unsupported_topology","invalid triangle arity")
                    check(np.all(ids>=0) and np.all(ids<len(pos)),"invalid_index","primitive index outside vertex range")
                    observed={k:acc(g,data,v,k) for k,v in attributes.items() if k.startswith("TEXCOORD_")}
                    def layersample(layer):
                        l=authored[layer]
                        uv=np.array(l["coordinates"],dtype=float)*[1,-1]+[0,1]
                        corners=np.array(l["triangle_loops"],dtype=np.int64)
                        check(corners.shape==t.shape and np.all(corners>=0) and np.all(corners<len(uv)),
                              "invalid_index","source corner outside range")
                        return uv[corners[mask].ravel()]
                    def combined(a,b):
                        a=np.column_stack([xyz[t[mask].ravel()],*a])
                        b=np.column_stack([pos[ids],*b])
                        return matching(a.reshape(-1,3,a.shape[1]),b.reshape(-1,3,b.shape[1]))
                    check(all(len(x)==len(pos) for x in observed.values()),
                          "invalid_index","UV count differs from POSITION")
                    if binding is None:
                        check(bool(observed),"uv_channel_missing","no carrier UV channel")
                        options={}
                        for channel,tex in sorted(observed.items()):
                            options[channel]=[]
                            for layer in sorted(authored):
                                q=combined([layersample(layer)],[tex[ids]])
                                if q["matched"]==max(mats[material],len(ids)//3):
                                    options[channel].append(layer)
                        if (not all(len(v)==1 for v in options.values()) or
                            set(authored)!={v[0] for v in options.values()} or
                            len(authored)!=len(options)):
                            add("uv_channel_not_verified","primitive",**sub,
                                reason="no unique full layer/channel correspondence",candidates=options)
                            continue
                        binding={k:v[0] for k,v in options.items()}
                    check(isinstance(binding,dict) and bool(binding) and
                          set(binding.values()) <= set(authored),"uv_channel_not_verified","untyped channel binding")
                    check(set(binding)<=set(observed),"uv_channel_missing","required channel absent")
                    extra=sorted(set(observed)-set(binding))
                    absent_source=sorted(set(authored)-set(binding.values()))
                    if extra or absent_source:
                        add("uv_channel_not_verified","channel",**sub,channels=extra,
                            source_layers_without_binding=absent_source,
                            reason="channel/layer without an exact binding")
                    channels=[]
                    for channel,layer in sorted(binding.items()):
                        score=combined([layersample(layer)],[observed[channel][ids]])
                        state=("triangle_mismatch" if score["matched"]!=max(mats[material],len(ids)//3) else
                               "ambiguous_match" if score["ambiguous_source_faces"] or score["ambiguous_carrier_faces"] else
                               "winding_mismatch" if score["winding_matched"]!=mats[material] else "matched")
                        add(state,"channel",**sub,channel=channel,source_uv=layer,carrier_triangles=len(ids)//3,**score)
                        channels.append(state)
                    joint=combined([layersample(x) for x in binding.values()],
                                   [observed[x][ids] for x in binding])
                    consistent=(joint["winding_matched"]==max(mats[material],len(ids)//3))
                    add("matched" if consistent and not (extra or absent_source) and all(x=="matched" for x in channels) else
                        "incomplete_primitive_proof","primitive",**sub,carrier_triangles=len(ids)//3,
                        required_channels=sorted(binding),joint_xyzuv=joint)
                except Failure as e:
                    add(e.status,"primitive",**sub,reason=str(e))
        except Failure as e:
            add(e.status,"object",**key,reason=str(e))
    for name in sorted(set(source)-found):
        add("missing_in_glb","object",object=name,source_triangles=len(source[name]["original"]["triangles"]))
    meshes_seen={n["mesh"] for i,n in enumerate(g["nodes"]) if i in scene_rows and "mesh" in n}
    for mi in sorted(set(range(len(g["meshes"]))) - meshes_seen):
        add("explicitly_excluded","mesh",mesh=mi,reason="uninstanced in default scene")
    by_level={}
    for level in sorted({r["level"] for r in rows}):
        by_level[level]=dict(Counter(r["status"] for r in rows if r["level"]==level))
    return dict(source_objects_expected=len(source),carrier_nodes_with_mesh=sum(names.values()),
                source_triangles_expected=expected_triangles,
                source_triangles_verified=sum(r["source_triangles"] for r in rows
                                              if r["level"]=="primitive" and r["status"]=="matched"),
                coverage_complete=bool(source) and all(r["status"]=="matched" for r in rows),
                diagnostics_by_level=by_level,rows=rows)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("audit",type=Path)
    p.add_argument("dex",type=int,nargs="+")
    p.add_argument("--witness-dir",type=Path)
    p.add_argument("--discover-channels",action="store_true")
    a=p.parse_args()
    out=[]
    for dex in a.dex:
        directory=a.audit/"Phase03/Models"/f"{dex:03}"
        model=Path(read(directory/"Result.json")["folder"])
        path=(a.witness_dir/f"{dex:03}.json") if a.witness_dir else None
        w=read(path if path and path.is_file() else a.audit/"Phase03C/ChannelDiagnosis"/f"{dex:03}.json")
        side=read(model/"MaterialSidecar.json")
        check(w["source_sha"]==side["source_sha256"],"coordinate_space_mismatch","source witness identity")
        blob=(model/"Asset.glb").read_bytes()
        g,data=glb(blob)
        out.append(dict(dex=dex,source_sha256=w["source_sha"],carrier_sha256=hashlib.sha256(blob).hexdigest(),
                        **audit(w,g,data,discover=a.discover_channels)))
    print(json.dumps(dict(profile="single-layer skinned bind witness; 1e-6 max XYZUV residual; winding separate; no visual approval",
                         models=out),indent=2))

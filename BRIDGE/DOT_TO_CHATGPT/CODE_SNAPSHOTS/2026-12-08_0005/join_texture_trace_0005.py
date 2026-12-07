from residues_0005 import *
import re
def decode(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def calc(tex,q):
    h,w=tex.shape[:2];xy=q*np.array([w,h])-.5;i,j=np.floor(xy).astype(int);sx,sy=xy-[i,j]
    taps=[]
    for a,b,t in ((i,j,(1-sx)*(1-sy)),(i+1,j,sx*(1-sy)),(i,j+1,(1-sx)*sy),(i+1,j+1,sx*sy)):
        v=tex[b%h,a%w]
        taps.append(dict(x=int(a%w),y=int(b%h),weight=float(t),bytes=v.tolist()))
    val=np.asarray([t["bytes"] for t in taps])/255.;weights=np.asarray([t["weight"] for t in taps])
    enc=weights@val;post=decode(enc[:3]);pre=weights@decode(val[:,:3])
    return dict(taps=taps,encoded=enc.tolist(),interpolate_before_decode=rgb(post*enc[3]).tolist(),
        decode_before_interpolate=rgb(pre*enc[3]).tolist())
def main(d):
    k=f"{d:03}";root=W/"Trace";baseline=read(W/"Strata.json")[k];ref=W/f"UVRef-{k}";ref_receipt=read(ref/"Reference.json")
    catalog=(root/k/f"Build{k}"/"bio_maps.hpp").read_text()
    out=[]
    modes=("u","v","gradX","gradY","lod","level","gradSample")
    for j,row in enumerate(baseline):
        label=row["label"]
        probes={}; hashes={}
        for m in modes:
            p=root/m/f"{k}-coverage/{label}.samples";probes[m]=read4(p,900,650);hashes[m]=sha(p)
        refs=[];rh=[]
        for i in range(4):
            q=ref_receipt[j*4+i];path=ref/f"{label}-{i}.float"
            if q["sha256"]!=sha(path):raise ValueError("Blender UV hash")
            refs.append(np.memmap(path,dtype="<f4",mode="r",shape=(650,900,4))[::-1]);rh.append(q["sha256"])
        points=[]
        if not row["points"]:continue
        prog=row["points"][0]["program"]
        m=re.search(rf'case {prog}: \{{\s*BioMap\(0,"([0-9a-f]{{64}})",(\d+),(\d+),1,0,0\);',catalog)
        if not m:raise ValueError("unverified expected repeat/bilinear atlas")
        atlas=root/k/f"Build{k}"/"raw"/(m[1]+".rgba")
        if sha(atlas)!=m[1]:raise ValueError("atlas mutated")
        texture=np.memmap(atlas,dtype="u1",mode="r",shape=(int(m[3]),int(m[2]),4))
        for p in row["points"]:
            x,y,s=p["x"],p["y"],p["sample"]
            def point(a,c=s):return a[y,x,c]
            def number(m,c=s):
                return float(np.frombuffer(point(probes[m],c)["rgba"].tobytes(),dtype="<f4")[0])
            depths=[float(point(g)["depth"]) for g in probes.values()]
            if any(z!=p["raw_depth"] for z in depths) or not np.isfinite(depths).all():
                points.append(dict(p,trace_status="unmatched depth probe",reported_depths=depths));continue
            uv=np.array([number("u"),number("v")]); rr=np.asarray(refs[s][y,x])
            if not np.all(np.isfinite(uv)):raise ValueError("invalid GPU UV")
            if rr[3]<.99999:
                points.append(dict(p,trace_status="unmatched Blender visibility"));continue
            buv=np.array([rr[0],1-rr[1]])
            samples=[dict(index=i,uv=[number("u",i),number("v",i)],
                          blender_uv=[float(refs[i][y,x,0]),float(1-refs[i][y,x,1])])
                     for i in range(4)]
            levels=[point(probes[name])["rgba"].tolist() for name in ("level","gradSample")]
            points.append(dict(p,dx_uv=uv.tolist(),blender_uv=buv.tolist(),input_uv_abs_diff=abs(uv-buv).tolist(),
                samples=samples,effective_clamped_lod=number("lod"),ddx_norm=number("gradX"),ddy_norm=number("gradY"),mip_count=1,
                sample_level_0=levels[0],sample_grad=levels[1],
                sample_diff=int(max(abs(np.asarray(levels[0])-levels[1]))),dx_uv_prediction=calc(texture,uv),
                blender_uv_prediction=calc(texture,buv)))
        out.append(dict(label=label,yaw=row["yaw"],sample_artifacts=hashes,blender_uv_artifacts=rh,atlas_sha256=m[1],
                        srgb_srv=28 if d==10 else 29,filter="MIN_MAG_LINEAR_MIP_POINT",address="WRAP/WRAP",points=points))
    (W/f"{k}-TextureTrace.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    for r in out:
        print(d,r["yaw"],[(p["x"],p["y"],p.get("input_uv_abs_diff"),p.get("sample_diff")) for p in r["points"][:2]],flush=True)
if __name__=="__main__":main(int(sys.argv[1]))

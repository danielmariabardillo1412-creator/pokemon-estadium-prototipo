from pathlib import Path
import sys,json
import numpy as np
W=Path(__file__).parent
P=W.parent/"Stadium03C-0005"
sys.path.insert(0,str(P))
from residues_0005 import read4,read,sha

def main():
    report=[]
    for d,pr,view,x,y in ((10,6,3,430,396),(11,2,2,322,288)):
        k=f"{d:03}"; lab=f"{view}_0"
        src=W/f"Focal-{k}"/f"{k}-coverage";uav=src/f"{lab}.focal"
        models=read4(src/f"{lab}.samples",900,650)
        vals=np.fromfile(uav,dtype="<f4").reshape(8,4,5,4)
        ids=read4(W.parent/f"Stadium03C-0004/Id4/{k}-coverage/{lab}.samples",900,650)
        prior=read4(P/f"{'D' if d==10 else 'B'}/{k}-coverage/{lab}.samples",900,650)
        r=read(P/f"{k}-TextureTrace.json")[view]["points"][0]
        if (r["x"],r["y"])!=(x,y):raise ValueError("unmatched prior example")
        rows=[]
        for i,v in enumerate(vals[pr]):
            if not np.isfinite(v).all():
                rows.append(dict(sample=i,witness="missing",actual=models["rgba"][y,x,i].tolist()));continue
            u,vy,depth,tri=map(float,v[0])
            m=ids["rgba"][y,x,i];dt=float(models["depth"][y,x,i]);pix=models["rgba"][y,x,i]
            actual=np.rint(v[1]*255).astype(int).tolist()
            rows.append(dict(sample=i,uv=[u,vy],tri=int(tri),depth=depth,pso=[float(f) for f in v[1]],
                raw_and_direct_uv=v[2].tolist(),dimensions_and_lod=v[3].tolist(),texel_at_level0=v[4].tolist(),
                expected_id= [int(m[0]),int(m[1])+256*int(m[2])],
                actual_color=pix.tolist(),previous_noninstrumented=prior["rgba"][y,x,i].tolist(),
                witness_matches_actual=actual==pix.tolist() and depth==dt,
                witness_matches_previous=actual==prior["rgba"][y,x,i].tolist(),
                blender_uv=r["samples"][i]["blender_uv"]))
        my=dict(dex=d,x=x,y=y,label=lab,program=pr,uav_sha256=sha(uav),rows=rows)
        report.append(my)
        print(d,[(z["sample"],z.get("tri"),z.get("uv"),z.get("witness_matches_actual"),z.get("witness_matches_previous")) for z in rows],flush=True)
    (W/"FocalResults.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
if __name__=="__main__":main()

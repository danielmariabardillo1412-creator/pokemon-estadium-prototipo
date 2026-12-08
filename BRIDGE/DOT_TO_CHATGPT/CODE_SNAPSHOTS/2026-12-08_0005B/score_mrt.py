from score_focal import *
def main():
    report=[]
    for d,pr,view,x,y in ((10,6,3,430,396),(11,2,2,322,288)):
        k=f"{d:03}"; lab=f"{view}_0"
        src=W/f"MRT-{k}"/f"{k}-coverage"
        f0=src/f"{lab}.mrt0";f1=src/f"{lab}.mrt1"
        a=np.fromfile(f0,dtype="<f4").reshape(4,4);b=np.fromfile(f1,dtype="<f4").reshape(4,4)
        models=read4(src/f"{lab}.samples",900,650)
        ids=read4(W.parent/f"Stadium03C-0004/Id4/{k}-coverage/{lab}.samples",900,650)
        prev=read4(P/f"{'D' if d==10 else 'B'}/{k}-coverage/{lab}.samples",900,650)
        r=read(P/f"{k}-TextureTrace.json")[view]["points"][0]
        if (r["x"],r["y"])!=(x,y):raise ValueError("unmatched prior example")
        rows=[]
        for i in range(4):
            q=a[i];m=ids["rgba"][y,x,i];dt=float(models["depth"][y,x,i]);pix=models["rgba"][y,x,i]
            rgb_prev=prev["rgba"][y,x,i].tolist()
            rows.append(dict(sample=i,uv=q[:2].tolist(),primitive=int(q[2]),program=int(q[3]),
                expected_program=int(m[0]),expected_primitive=int(m[1])+256*int(m[2]),
                direct_sample_level0_r=float(b[i,0]),ddx=float(b[i,1]),ddy=float(b[i,2]),
                readback_sample_index=int(b[i,3]),actual_color=pix.tolist(),previous_noninstrumented=rgb_prev,
                depth=dt,prev_depth=float(prev["depth"][y,x,i]),
                unchanged_sample_context=pix.tolist()==rgb_prev and dt==float(prev["depth"][y,x,i]),
                blender_uv=r["samples"][i]["blender_uv"]))
        report.append(dict(dex=d,x=x,y=y,label=lab,program=pr,uv_artifact=sha(f0),sampler_artifact=sha(f1),rows=rows))
        print(d,[(r["sample"],r["primitive"],r["expected_primitive"],r["uv"],r["unchanged_sample_context"],r["readback_sample_index"]) for r in rows],flush=True)
    (W/"MrtResults.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
if __name__=="__main__":main()

from pathlib import Path
import sys,json
import numpy as np
W=Path(__file__).parent
P=W.parent/"Stadium03C-0004"
sys.path.insert(0,str(P))
from compare_reference_0004 import rgb,erode,stats
from verify_fixture_0004 import read4,sha
def read(p):return json.loads(p.read_bytes())
def views(d):
    k=f"{d:03}";g=P/f"Frequency/{k}-coverage";r=P/f"Ref-{k}";ids=P/f"Id4/{k}-coverage"
    rc=read(g/"Receipt.json");refs=read(r/"Reference.json");hist=read(P/f"{k}-RefComparison-SampleFrequency.json");material=read(P/f"{k}-MaterialMetrics.json")
    for j,f in enumerate(rc["views"]):
        label=f["label"]
        fp=g/f"{label}.samples";ip=ids/f"{label}.samples"
        if sha(fp)!=hist[j]["dx11_sample_file_sha256"] or sha(ip)!=material[j]["id_buffer_sha256"]:raise ValueError("unverified buffers")
        a=read4(fp,900,650); m=read4(ip,900,650)
        rr=[]
        for i in range(4):
            q=refs[j*4+i];path=r/f"{label}-{i}.float"
            if q["sha256"]!=sha(path):raise ValueError("unverified reference")
            rr.append(np.fromfile(path,dtype="<f4").reshape(650,900,4)[::-1])
        rr=np.stack(rr,axis=2);alpha=rr[:,:,:,3]
        ref=rgb(rr[:,:,:,:3]/np.maximum(alpha[:,:,:,None],1.e-6))
        yield f,a,m,alpha,ref
def main():
    report={}
    for d,material in ((10,"BodyVco01"),(11,"Eye"),(98,"Body00")):
        results=[]
        for f,a,m,alpha,ref in views(d):
            bind=next(x for x in f["expected"] if x["material_name"]==material)
            ga=a["rgba"][:,:,:,3];gid=m["rgba"][:,:,:,0]
            eligible=(alpha>.99999)&(ga==255)&(a["depth"]==m["depth"])&(m["rgba"][:,:,:,3]==255)
            reg=eligible&(gid==bind["program"])
            delta=np.max(np.abs(a["rgba"][:,:,:,:3].astype(int)-ref.astype(int)),axis=3)
            sel=np.argwhere(reg&(delta>2))
            order=sorted(sel,key=lambda p:(-delta[tuple(p)],*p))[:6]
            worst=[]
            for y,x,s in order:
                row=m["rgba"][y,x,s];worst.append(dict(x=int(x),y=int(y),sample=int(s),delta=int(delta[y,x,s]),
                   dx=a["rgba"][y,x,s].tolist(),blender=ref[y,x,s].tolist(),raw_depth=float(a["depth"][y,x,s]),
                   material=material,program=bind["program"],primitive=bind["primitive"],triangle=int(row[1])+int(row[2])*256,
                   all_rgba=a["rgba"][y,x].tolist()))
            results.append(dict(label=f["label"],yaw=f["yaw"],points=worst,
                total=int(reg.sum()),failed=len(sel)))
        report[f"{d:03}"]=results
    (W/"Strata.json").write_text(json.dumps(report,indent=2)+"\n")
    for d,r in report.items():print(d,[(x["yaw"],x["failed"],x["points"][:1]) for x in r],flush=True)
if __name__=="__main__":main()

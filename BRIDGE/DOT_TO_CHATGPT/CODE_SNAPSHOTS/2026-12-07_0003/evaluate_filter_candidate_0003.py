"""Use the same strict interior to measure the diagnosed sampling correction."""
from metrics_0003 import *

def run(dex):
    base=WORK/f"{dex:03}-coverage_one"; exp=WORK/f"{dex:03}-filter_one"
    blend=WORK/f"{dex:03}-Blender-coverage_narrow"
    a,b=read(base/"Receipt.json"),read(exp/"Receipt.json")
    out=[]
    for q,r in zip(a["views"],b["views"],strict=True):
        if q["label"]!=r["label"] or q["expected"]!=r["expected"]:raise ValueError("unmatched frame")
        for d,e in zip(q["draws"],r["draws"],strict=True):
            if d["binding"]!=e["binding"]:raise ValueError("different projection")
            ds,es=d["state"].copy(),e["state"].copy()
            ss,ts=ds.pop("srv_sampler_slots"),es.pop("srv_sampler_slots")
            if ds!=es:raise ValueError("uncontrolled state change")
            expected=([ss[0].replace("29,","28,",1)]+ss[1:]) if dex==10 else ss
            if ts!=expected:raise ValueError("unexpected SRV variation")
        label=q["label"]
        ref=read(blend/f"{label}.json")
        x=get(base/f"{label}.png",q["png_sha256"]);y=get(exp/f"{label}.png",r["png_sha256"]);z=get(blend/f"{label}.png",ref["image_sha256"])
        if not np.array_equal(x[:,:,3],y[:,:,3]):raise ValueError("changed coverage")
        if dex!=10 and not np.array_equal(x,y):raise ValueError("control regression")
        opaque=(x[:,:,3]==255)&(z[:,:,3]==255)
        inside=erode(opaque,2)
        out.append(dict(label=label,yaw=q["yaw"],before=rgb_delta(x,z,inside),after=rgb_delta(y,z,inside),
            after_uneroded=rgb_delta(y,z,opaque),excluded=int(opaque.sum()-inside.sum()),
            color_changed=int((x[:,:,:3]!=y[:,:,:3]).any(axis=2).sum()),
            input_output_pngs=[q["png_sha256"],r["png_sha256"],ref["image_sha256"]]))
    (WORK/f"{dex:03}-FilterCandidate.json").write_text(json.dumps(out,indent=2)+"\n")
    for p in out:print(dex,p["yaw"],p["before"]["within_2"],p["after"]["within_2"],p["color_changed"])

if __name__=="__main__":run(int(sys.argv[1]))

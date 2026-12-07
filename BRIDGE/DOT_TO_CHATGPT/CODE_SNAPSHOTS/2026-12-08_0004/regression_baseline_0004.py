"""Read the historical GPU artifacts without touching their directory."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image
W=Path(__file__).parent
B=Path(os.environ["TEMP"])/"Stadium03C-0003"
Bridge=Path(os.environ["TEMP"])/"StadiumS-Bridge-Public-20261207"
pub=Bridge/"BRIDGE/DOT_TO_CHATGPT"
sys.path.insert(0,str(B))
from metrics_0003 import erode, masks, rgb_delta, compare_camera
from run_audit_0003 import local_asset, strict_rows
from instrument_0003 import OLD,NAMES,DATA,sha,read
S=("coverage","geometry","id","coverage_one","id_one","filter_one")
guard={}
def pin(p,h):
    if sha(p)!=h:raise ValueError(f"baseline sha mismatch in {p.name}")
    guard[p]=h
def image(p,h):
    pin(p,h)
    with Image.open(p) as im:
        if im.mode!="RGBA" or im.size!=(900,650):raise ValueError("RGBA contract")
        return np.array(im)
def equal(a,b):
    if a!=b:raise ValueError("recomputed metric changed")
def main():
    m=pub/"CODE_SNAPSHOTS/2026-12-07_0003"
    for r in read(m/"MANIFEST.json")["files"]:pin(m/r["path"],r["sha256"])
    main_exe=Path("F:/pokemon estadium/stadion.exe")
    pin(main_exe,"2c24e132a10a7a70395c6fd2412337938cdc4718d264b2b3c6992eb122c41e31")
    report=[]; maxima=[]
    for d,tag in NAMES.items():
        key=f"{d:03}"
        historic=read(OLD/tag/"FitDrawEvidence.json")
        glb,blend,vis=local_asset(d,historic)
        pin(glb,historic["geometry_sha256"]);pin(blend,historic["source_sha256"])
        rec={}
        for mode in S:
            root=B/f"{key}-{mode}";loc=root/"Receipt.json"; q=read(loc);rec[mode]=q
            published=pub/f"LOGS/2026-12-07_0003/{key}-{mode}-DrawCamera.json"
            equal(q,read(published))
            pins=q["pins"];host=B/("HostOne" if mode in ("coverage_one","id_one","filter_one") else "Host")
            dll=B/("BuildFilter010" if mode=="filter_one" and d==10 else f"BuildId{key}" if mode in ("id","id_one") else f"Build{key}")
            pin(host/"audit.exe",pins["host"]);pin(dll/"audit.dll",pins["dll"])
            pin(dll/"bio_shader.hpp",pins["shader"]);pin(dll/"bio_maps.hpp",pins["map_header"])
            pin(root/"scene.log",q["log_sha256"])
            equal([x["yaw"] for x in q["views"]],[0,47,135,180])
            for v in q["views"]:
                keys={tuple(x[k] for k in ("node","mesh","primitive")):x for x in v["expected"]}
                strict_rows(keys,v["draws"]);pin(root/(v["label"]+".png"),v["png_sha256"])
                pin(root/(v["label"]+".rgba"),v["rgba_sha256"])
        metrics=read(B/f"{key}-Metrics.json"); c=read(B/f"{key}-FilterCandidate.json")
        wit=read(OLD/"098.json" if d==98 else DATA/f"Phase03C/ChannelDiagnosis/{key}.json")
        world=np.array([p for v in wit["objects"].values() for p in v["original"]["world"]])
        rows=[]
        for i,v in enumerate(rec["geometry"]["views"]):
            lab=v["label"]
            def dx(mode):
                return image(B/f"{key}-{mode}"/f"{lab}.png",rec[mode]["views"][i]["png_sha256"])
            def bl(mode):
                path=B/f"{key}-Blender-{mode}"
                r=read(path/f"{lab}.json");pin(path/f"{lab}-Camera.json",r["contract_sha256"])
                return image(path/f"{lab}.png",r["image_sha256"]),r
            g,gr=bl("geometry"); p,_=bl("coverage"); z,_=bl("coverage_narrow")
            h=dx("geometry"); a=dx("coverage"); x=dx("coverage_one"); y=dx("filter_one")
            cm=compare_camera(v,gr,historic["fit"],world)
            equal(cm,metrics["views"][i]["camera"])
            giou=masks(h[:,:,3],g[:,:,3]);equal(giou,metrics["views"][i]["geometry"])
            equal(int(np.sum(h[:,:,3]!=a[:,:,3])),metrics["views"][i]["dx11_alpha_vs_flat"]["exact_pixel_mismatches"])
            inner=erode((a[:,:,3]==255)&(p[:,:,3]==255)&(h[:,:,3]>127)&(g[:,:,3]>127),2)
            initial=rgb_delta(a,p,inner);equal(initial,metrics["views"][i]["color"]["radius_2"])
            eligible=erode((x[:,:,3]==255)&(z[:,:,3]==255),2)
            before=rgb_delta(x,z,eligible);after=rgb_delta(y,z,eligible)
            equal(before,c[i]["before"]);equal(after,c[i]["after"])
            delta=np.abs(y[:,:,:3].astype(int)-z[:,:,:3].astype(int))
            if d==10 and v["yaw"]==180:
                for py,px,channel in zip(*np.where((delta==112)&eligible[:,:,None]),strict=True):
                    maxima.append(dict(x=int(px),y=int(py),channel="RGB"[channel],
                        before=x[py,px].tolist(),after=y[py,px].tolist(),blender=z[py,px].tolist(),label=lab))
            rows.append(dict(label=lab,yaw=v["yaw"],camera_max=cm["max_pixels"],draws=len(v["draws"]),
                geometry_iou=giou["strict_iou"],initial=initial["within_2"],before=before["within_2"],after=after["within_2"]))
        report.append(dict(dex=d,fixtures=rows))
    if not maxima:raise ValueError("112/255 not reproduced")
    for p,h in guard.items():pin(p,h)
    result=dict(baseline="2d7ebd3f2beffc40c9e5e894c530aa0d3c931b41",bridge="fad2d7690d3fa3555a3e5ecde199c9e02d410b30",hashes_checked=len(guard),
      protected_exe=guard[main_exe],views=report,maxima_112=maxima)
    (W/"Baseline.json").write_text(json.dumps(result,indent=2)+"\n")
    print(len(guard),"pinned artifacts; 12 matched metrics; maxima:",maxima,flush=True)
if __name__=="__main__":main()

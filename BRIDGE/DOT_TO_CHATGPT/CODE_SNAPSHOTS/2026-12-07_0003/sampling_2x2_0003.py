"""Factorial treatment of pixel filter width and DX11 MSAA on one fixed interior."""
from metrics_0003 import *

def run(dex,bundle=WORK):
    four=bundle/f"{dex:03}-coverage"; one=bundle/f"{dex:03}-coverage_one"
    bc=bundle/f"{dex:03}-Blender-coverage"; bn=bundle/f"{dex:03}-Blender-coverage_narrow"
    f,o=read(four/"Receipt.json"),read(one/"Receipt.json")
    if f["format"]["samples"]!="4" or o["format"]["samples"]!="1":raise ValueError("unexpected sample counts")
    out=[]
    for a,b in zip(f["views"],o["views"],strict=True):
        label=a["label"]
        if a["label"]!=b["label"] or len(a["draws"])!=len(b["draws"]):raise ValueError("coverage mismatch")
        if any(z["binding"]["shader_matrix"]!=y["binding"]["shader_matrix"] or z["state"]!=y["state"]
               for z,y in zip(a["draws"],b["draws"],strict=True)):raise ValueError("non-sampling state changed")
        ac=get(four/f"{label}.png",a["png_sha256"]);ao=get(one/f"{label}.png",b["png_sha256"])
        cr,nr=read(bc/f"{label}.json"),read(bn/f"{label}.json")
        cc=get(bc/f"{label}.png",cr["image_sha256"]);cn=get(bn/f"{label}.png",nr["image_sha256"])
        inner=erode((ac[:,:,3]==255)&(ao[:,:,3]==255)&(cc[:,:,3]==255)&(cn[:,:,3]==255),2)
        r=dict(label=label,yaw=a["yaw"],
            dx4_cyc_default=rgb_delta(ac,cc,inner),dx4_cyc_narrow=rgb_delta(ac,cn,inner),
            dx1_cyc_default=rgb_delta(ao,cc,inner),dx1_cyc_narrow=rgb_delta(ao,cn,inner),
            dx4_vs_dx1=rgb_delta(ac,ao,inner),cyc_default_vs_narrow=rgb_delta(cc,cn,inner))
        out.append(r)
        print(dex,a["yaw"],*[round(r[k]["within_2"],6) for k in ("dx4_cyc_default","dx4_cyc_narrow","dx1_cyc_default","dx1_cyc_narrow")])
    (bundle/f"{dex:03}-Sampling2x2.json").write_text(json.dumps(out,indent=2)+"\n")

if __name__=="__main__":run(int(sys.argv[1]))

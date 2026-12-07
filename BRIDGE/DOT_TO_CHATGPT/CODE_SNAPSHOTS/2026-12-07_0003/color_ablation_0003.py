"""Trace material-wise color residuals and isolate Blender pixel-filter width."""
from metrics_0003 import *

def run(dex,bundle=WORK):
    cov=bundle/f"{dex:03}-coverage"
    geo=bundle/f"{dex:03}-geometry"
    ref=bundle/f"{dex:03}-Blender-coverage"
    narrow=bundle/f"{dex:03}-Blender-coverage_narrow"
    ids=bundle/f"{dex:03}-id"
    s=read(cov/"Receipt.json"); tags=read(ids/"Receipt.json"); ng=read(geo/"Receipt.json")
    default_metrics=read(bundle/f"{dex:03}-Metrics.json")
    tier=[]
    contact=Image.new("RGB",(1500,1100),(24,25,30)); p=ImageDraw.Draw(contact)
    for i,(v,tag,g0,q) in enumerate(zip(s["views"],tags["views"],ng["views"],default_metrics["views"],strict=True)):
        label=v["label"]
        if not q["same_sampling_gate"] or {v["label"],tag["label"],g0["label"],q["label"]}!={label}:raise ValueError("unapproved geometry or label")
        if any(a["binding"]["shader_matrix"]!=b["binding"]["shader_matrix"] or a["state"]!=b["state"] or a["program"]!=b["program"] for a,b in zip(v["draws"],tag["draws"],strict=True)):
            raise ValueError("material ID changed actual draw contract")
        st=read(ref/f"{label}.json"); n=read(narrow/f"{label}.json")
        for key in ("view","projection","camera_world","samples","model","pose","resolution","color_profile","exposure","gamma"):
            if st["camera"][key]!=n["camera"][key]:raise ValueError("more than one variable changed")
        if not (.0099<=n["camera"]["filter_width"]<=.0101):raise ValueError("narrow width did not apply")
        a=get(cov/f"{label}.png",v["png_sha256"]);b=get(ref/f"{label}.png",st["image_sha256"])
        c=get(narrow/f"{label}.png",n["image_sha256"]);m=get(ids/f"{label}.png",tag["png_sha256"])
        gg=get(geo/f"{label}.png",g0["png_sha256"])
        interior=erode((a[:,:,3]==255)&(b[:,:,3]==255)&(c[:,:,3]==255)&(gg[:,:,3]==255),2)
        shared=rgb_delta(a,b,interior); alternative=rgb_delta(a,c,interior)
        by=[]
        color_name={}
        for pr in tag["expected"]:
            z=pr["program"]; color_name[z]=pr["material_name"]
        for z,name in sorted(color_name.items()):
            # Exact RGB code plus all neighbours and full alpha reject MSAA mixing.
            inside=erode((m[:,:,0]==z)&(m[:,:,1]==z*z)&(m[:,:,2]==0)&(m[:,:,3]==255),2)&interior
            if inside.any():
                by.append(dict(name=name,id=z,baseline=rgb_delta(a,b,inside),narrow=rgb_delta(a,c,inside)))
            else:by.append(dict(name=name,id=z,excluded="no uncontested fully covered interior"))
        a0=np.abs(a[:,:,:3].astype(np.int16)-b[:,:,:3].astype(np.int16)).max(axis=2)
        a1=np.abs(a[:,:,:3].astype(np.int16)-c[:,:,:3].astype(np.int16)).max(axis=2)
        failures=(a0>2)&interior
        tier.append(dict(label=label,yaw=v["yaw"],sample_comparison="identical fully covered mask, 2 pixel erosion",
           baseline=shared,narrow=alternative,blender_only_change=rgb_delta(b,c,interior),
           original_failed=int(failures.sum()),failures_removed=int(((a1<=2)&failures).sum()),
           failures_introduced=int(((a0<=2)&(a1>2)&interior).sum()),
           per_material=by,capture_hashes=dict(blender_default=st["image_sha256"],
               blender_narrow=n["image_sha256"],dx11=v["png_sha256"],id=tag["png_sha256"])))
        def heat(d):return Image.fromarray(np.uint8(np.minimum(d*16,255))*interior)
        p.text((6,275*i+10),f"{dex:03} {v['yaw']} deg | Blender default | DX11 | Blender filter width .01 | error default | error .01",fill="white")
        for j,im in enumerate((Image.fromarray(b),Image.fromarray(a),Image.fromarray(c),heat(a0),heat(a1))):
            contact.paste(im.convert("RGB").resize((300,220)),(j*300,275*i+35))
    contact.save(bundle/f"{dex:03}-LOCAL-Color.png")
    (bundle/f"{dex:03}-ColorAB.json").write_text(json.dumps(tier,indent=2)+"\n")
    for x in tier: print(dex,x["yaw"],x["baseline"]["within_2"],x["narrow"]["within_2"],x["failures_removed"],flush=True)

if __name__=="__main__":run(int(sys.argv[1]))

"""Separate visible material-selection differences from same-material color errors."""
from metrics_0003 import *

def srgb(code):
    return int(round(255*(12.92*code if code<=.0031308 else 1.055*code**(1/2.4)-.055)))

def run(dex,bundle=WORK):
    dx=bundle/f"{dex:03}-coverage_one"; did=bundle/f"{dex:03}-id_one"
    bc=bundle/f"{dex:03}-Blender-coverage_narrow"; bid=bundle/f"{dex:03}-Blender-id_narrow"
    a0,a1=read(dx/"Receipt.json"),read(did/"Receipt.json");out=[]
    for a,d in zip(a0["views"],a1["views"],strict=True):
        label=a["label"]
        if label!=d["label"] or a["tick"]!=d["tick"]:raise ValueError("ID identity")
        refs=[read(p/f"{label}.json") for p in (bc,bid)]
        for k in ("camera_world","view","projection","model","pose","yaw","tick","samples","filter_width"):
            if refs[0]["camera"][k]!=refs[1]["camera"][k]:raise ValueError("reference mismatch "+k)
        color_dx=get(dx/f"{label}.png",a["png_sha256"]);id_dx=get(did/f"{label}.png",d["png_sha256"])
        color_bl=get(bc/f"{label}.png",refs[0]["image_sha256"]);id_bl=get(bid/f"{label}.png",refs[1]["image_sha256"])
        ids=np.zeros(id_bl.shape[:2],dtype=np.uint8)
        for k in sorted(a0["pins"]["programs"].values()):
            ids[np.all(id_bl[:,:,:3]==[srgb(k/32),srgb(k*k/256),0],axis=2)]=k
        dxid=id_dx[:,:,0].copy()
        dxid[(dxid.astype(np.int16)**2!=id_dx[:,:,1])|(id_dx[:,:,2]!=0)]=0
        both=erode((color_dx[:,:,3]==255)&(color_bl[:,:,3]==255),2)
        agreed=(ids==dxid)&(ids!=0)
        known=(ids!=0)&(dxid!=0)
        fail=np.max(np.abs(color_dx[:,:,:3].astype(np.int16)-color_bl[:,:,:3].astype(np.int16)),axis=2)>2
        names={v:k for k,v in a0["pins"]["programs"].items()}
        per=[]
        for k in names:
            r=both & agreed & (ids==k)
            if r.any():
                yd,xd=np.where(r & fail)
                worst=sorted(zip(yd,xd),key=lambda p:max(np.abs(color_dx[p[0],p[1],:3].astype(int)-color_bl[p[0],p[1],:3].astype(int))),reverse=True)[:3]
                per.append(dict(material=names[k],program=k,metrics=rgb_delta(color_dx,color_bl,r),
                   worst=[dict(x=int(x),y=int(y),dx=color_dx[y,x,:3].tolist(),blender=color_bl[y,x,:3].tolist()) for y,x in worst]))
        r=dict(label=label,yaw=a["yaw"],both=int(both.sum()),positive_id_agreement=int((both&agreed).sum()),different_ids=int((both&known&~agreed).sum()),
            excluded_id_mix_or_unknown=int((both&~known).sum()),color_fail_total=int((both&fail).sum()),
            color_fail_same_id=int((both&fail&agreed).sum()),color_fail_different_id=int((both&fail&known&~agreed).sum()),
            color_fail_id_excluded=int((both&fail&~known).sum()),per_material=per,
            image_hashes=dict(DX_color=a["png_sha256"],DX_ID=d["png_sha256"],BL_color=refs[0]["image_sha256"],BL_ID=refs[1]["image_sha256"]))
        out.append(r)
        print(dex,a["yaw"],r["color_fail_total"],r["color_fail_same_id"],r["color_fail_different_id"],r["color_fail_id_excluded"],flush=True)
    (bundle/f"{dex:03}-VisibleID.json").write_text(json.dumps(out,indent=2)+"\n")

if __name__=="__main__":run(int(sys.argv[1]))

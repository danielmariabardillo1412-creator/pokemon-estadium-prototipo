"""Separate physical sample and resolved comparisons, with explicit ambiguity."""
from verify_fixture_0004 import *
from PIL import Image,ImageFilter
def rgb(rgb):
    return np.rint(255*np.clip(np.where(rgb<=.0031308,12.92*rgb,1.055*np.maximum(rgb,0)**(1/2.4)-.055),0,1)).astype(np.uint8)
def erode(a):
    return np.asarray(Image.fromarray(a.astype("u1")).filter(ImageFilter.MinFilter(5)))>0
def stats(a,b,m):
    delta=np.abs(a.astype(np.int16)-b.astype(np.int16))[m]
    if not len(delta):raise ValueError("empty valid region")
    dp=delta.max(axis=1)
    return dict(count=len(delta),within_2=float(np.mean(dp<=2)),mae=delta.mean(axis=0).tolist(),
                max=delta.max(axis=0).tolist(),percentiles=np.percentile(dp,[50,90,95,99]).tolist())
def main(d,variant=False):
    k=f"{d:03}";g=(W/"Frequency" if variant else W)/f"{k}-coverage"; b=W/f"Ref-{k}"
    ref=json.loads((b/"Reference.json").read_bytes());p=json.loads((g/"Receipt.json").read_bytes())
    f=json.loads((W/"FixtureEvidence.json").read_bytes());offset=f["gpu"]["reported_offsets"]
    lut=np.asarray(f["lut_for_sweep"],dtype="u1")
    out=[];contact=Image.new("RGB",(1620,650),(22,22,22))
    for j,gpu in enumerate(p["views"]):
        label=gpu["label"];fp=g/(label+".samples");main_rgba=g/(label+".rgba")
        if sha(main_rgba)!=gpu["rgba_sha256"]:raise ValueError("unverified DX11 frame")
        raw=read4(fp,900,650)["rgba"]
        resolved=np.fromfile(main_rgba,dtype="u1").reshape(650,900,4)
        rb=[];rbs=[];hashes=[]
        for i in range(4):
            q=ref[j*4+i];path=b/f"{label}-{i}.float"
            if (q["label"],q["sample"],q["offset"],q["sha256"])!=(label,i,offset[i],sha(path)):
                raise ValueError("Blender sample identity")
            r=np.fromfile(path,dtype="<f4").reshape(650,900,4)[::-1].copy()
            if not np.all(np.isfinite(r)):raise ValueError("nonfinite reference")
            rgba=np.empty((650,900,4),dtype=np.uint8)
            # Blender EXR stores premultiplied linear. Only full/zero alpha is eligible in this opaque fixture.
            a=r[:,:,3];frac=(a>0)&(a<.99999)
            rgba[:,:,:3]=np.where((a>.5)[:,:,None],rgb(r[:,:,:3]/np.maximum(a[:,:,None],1.e-6)),[19,23,31])
            rgba[:,:,3]=np.where(a>.5,255,0)
            rb.append(rgba);rbs.append(frac);hashes.append(q["sha256"])
        target=np.stack(rb,axis=2); frac=np.stack(rbs,axis=2)
        bmask=target[:,:,:,3]==255; gmask=raw[:,:,:,3]==255
        opaque_all=np.all(bmask & gmask & (~frac),axis=2)
        samples=[]
        for i in range(4):
            mask=bmask[:,:,i]&gmask[:,:,i]&(~frac[:,:,i])
            samples.append(dict(index=i,offset=offset[i],unfiltered=stats(raw[:,:,i,:3],target[:,:,i,:3],mask),
                inward2=stats(raw[:,:,i,:3],target[:,:,i,:3],erode(mask)),
                only_gpu=int((gmask[:,:,i]&~bmask[:,:,i]).sum()),only_blender=int((~gmask[:,:,i]&bmask[:,:,i]).sum()),
                ambiguous_cyc_alpha=int(frac[:,:,i].sum())))
        rgbres=lut[target.sum(axis=2)]
        rows=dict(label=label,yaw=gpu["yaw"],sample_rows=samples,
            resolved_uneroded=stats(resolved[:,:,:3],rgbres[:,:,:3],opaque_all),
            resolved_inward2=stats(resolved[:,:,:3],rgbres[:,:,:3],erode(opaque_all)),
            resolved_excluded_by_erosion=int(opaque_all.sum()-erode(opaque_all).sum()),
            difference_in_resolved_alpha=int((resolved[:,:,3]!=rgbres[:,:,3]).sum()),
            rgb_reference_sample_hashes=hashes,dx11_sample_file_sha256=sha(fp))
        if d==10 and gpu["yaw"]==180:
            rows["historical_residue_coordinate"]=dict(x=449,y=483,
                original_dx_color=raw[483,449].tolist(),cycles_sample_color=target[483,449].tolist(),
                reconstructed=rgbres[483,449].tolist(),dx_resolved=resolved[483,449].tolist())
        out.append(rows)
        heat=np.uint8(np.minimum(255,24*np.max(np.abs(resolved[:,:,:3].astype(int)-rgbres[:,:,:3].astype(int)),axis=2))*opaque_all)
        for col,t in enumerate((resolved[:,:,:3],rgbres[:,:,:3],heat,*[target[:,:,i,:3] for i in range(4)])):
            contact.paste(Image.fromarray(t).convert("RGB").resize((225,156)),(col*230,j*161))
        print(d,label,[round(z["inward2"]["within_2"],5) for z in samples],rows["resolved_inward2"]["within_2"],flush=True)
    (W/f"{k}-RefComparison{'-SampleFrequency' if variant else ''}.json").write_text(json.dumps(out,indent=2)+"\n")
    dst=W/"Contactos_LOCAL";dst.mkdir(exist_ok=True)
    contact.save(dst/f"{k}-MSAA4{'-SampleFrequency' if variant else ''}.png")
if __name__=="__main__":
    import sys
    main(int(sys.argv[1]),"--sample-frequency" in sys.argv)

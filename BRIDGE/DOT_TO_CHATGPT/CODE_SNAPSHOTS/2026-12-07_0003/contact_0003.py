"""Generate private comparison sheets; do not commit generated images."""
from metrics_0003 import *

def run(dex):
    names=["Blender-coverage_narrow","coverage_one","filter_one","Blender-geometry","geometry"]
    cov,base,after,bl,dx=[WORK/f"{dex:03}-{n}" for n in names]
    sheets=WORK/"Contactos_LOCAL";sheets.mkdir(exist_ok=True)
    stats=read(WORK/f"{dex:03}-FilterCandidate.json")
    canvas=Image.new("RGB",(1620,940),(26,27,30)); p=ImageDraw.Draw(canvas)
    for i,r in enumerate(stats):
        label=r["label"]
        hashes=r["input_output_pngs"]
        images=[get(a/f"{label}.png",d) for a,d in zip((cov,base,after),(hashes[2],hashes[0],hashes[1]),strict=True)]
        for a in (bl,dx):
            h=(read(a/f"{label}.json")["image_sha256"] if a==bl else next(v["png_sha256"] for v in read(a/"Receipt.json")["views"] if v["label"]==label))
            images.append(get(a/f"{label}.png",h))
        mask_bl=images[3][:,:,3];mask_dx=images[4][:,:,3]
        xb,xd=mask_bl>127,mask_dx>127
        overlay=np.zeros((SIZE[1],SIZE[0],3),dtype=np.uint8)
        overlay[xb&xd]=(150,150,150);overlay[xb&~xd]=(235,100,75);overlay[xd&~xb]=(75,160,235)
        delta=np.minimum(255,24*np.max(np.abs(images[0][:,:,:3].astype(np.int16)-images[2][:,:,:3].astype(np.int16)),axis=2))
        delta=np.uint8(delta*erode((images[0][:,:,3]==255)&(images[2][:,:,3]==255),2))
        tiles=(images[0],images[1],images[2],mask_bl,mask_dx,overlay,delta)
        p.text((6,i*235+8),f"{dex:03} {r['yaw']} deg | Blender | stale DX11 | Candidate DX11 | masks (Blender / DX11) | overlay | color delta | n0={r['before']['within_2']:.6f}: n1={r['after']['within_2']:.6f}",fill="white")
        for j,t in enumerate(tiles):
            canvas.paste(Image.fromarray(t).convert("RGB").resize((228,169)),(j*230,i*235+31))
    canvas.save(sheets/f"{dex:03}.png")
if __name__=="__main__":[run(d) for d in (10,11,98)]

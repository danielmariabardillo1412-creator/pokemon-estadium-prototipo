"""Read-only view comparison using frozen source references and unfiltered intersections."""
from run05 import C,P,A,a,read,sha,pos0
import hashlib,json,numpy as np
from pathlib import Path
rt=np.dtype([("rgba", "u1",(4,)),("depth","<f4"),("xy","<f4",(2,))])
H=650;W=900
def pct(d):
 if len(d)==0:return None
 return dict(n=int(d.size),mean=float(d.mean()),p95=float(np.percentile(d,95)),p99=float(np.percentile(d,99)),
     max=int(d.max()),within2=float((d<=2).mean()),count_gt2=int((d>2).sum()))
def dist(raw,ref):
 return np.max(np.abs(raw[...,:3].astype(np.int16)-ref[...,:3].astype(np.int16)),axis=-1)
def iou(a,b,good):
 x=((a|b)&good).sum()
 return int(((a&b)&good).sum())/int(x) if x else None
def srgb(a):
 return np.uint8(np.rint(255*np.clip(np.where(a<=.0031308,12.92*a,1.055*np.maximum(a,0)**(1/2.4)-.055),0,1)))
L=np.asarray(read(P/"Stadium03C-0004/FixtureEvidence.json")["lut_for_sweep"],dtype="u1")
out={}
for d in (10,11):
 k=f"{d:03}"
 cases=[r for r in read(C/"Views-Receipts.json") if r["species"]==k]
 assert len(cases)==3 and len({(q["frame_sha"],q["resolved_sha"]) for q in cases})==1
 v=cases[0]; label=v["label"]
 o=C/f"View-{k}-0"
 n=o/(label+".samples");rr=o/(label+".rgba"); assert sha(n)==v["frame_sha"] and sha(rr)==v["resolved_sha"] and v["positions_match"]
 tag=hashlib.sha256(b"original").hexdigest()[:16]
 orig=a.old/k/f"Run-{tag}-0"/f"{k}-coverage"
 before=orig/(label+".samples"); br=orig/(label+".rgba")
 z0=np.fromfile(before,dtype=rt).reshape(H,W,4)
 z1=np.fromfile(n,dtype=rt).reshape(H,W,4)
 d0=np.fromfile(br,dtype="u1").reshape(H,W,4)
 d1=np.fromfile(rr,dtype="u1").reshape(H,W,4)
 refdir=P/"Stadium03C-0004"/f"Ref-{k}"
 data=read(refdir/"Reference.json")
 rgb=[]; amb=[]; pins=[]
 for s in range(4):
  f=refdir/f"{label}-{s}.float"
  r=next(r for r in data if r["label"]==label and r["sample"]==s)
  assert r["offset"]==pos0[s] and r["sha256"]==sha(f)
  b=np.fromfile(f,dtype="<f4").reshape(H,W,4)[::-1]
  assert np.all(np.isfinite(b))
  opa=b[:,:,3]>.5
  c=np.empty((H,W,4),dtype=np.uint8)
  c[:,:,:3]=np.where(opa[...,None],srgb(b[:,:,:3]/np.maximum(b[:,:,3,None],1.e-6)),[19,23,31])
  c[:,:,3]=np.where(opa,255,0)
  rgb.append(c);amb.append((b[:,:,3]>0)&(b[:,:,3]<.99999));pins.append(r["sha256"])
 r=np.stack(rgb,axis=2); bad=np.stack(amb,axis=2)
 p0=z0["rgba"];p1=z1["rgba"]
 m0=p0[...,3]==255;m1=p1[...,3]==255;bm=r[...,3]==255
 eligible=m0&m1&bm&~bad
 diff0=dist(p0,r);diff1=dist(p1,r)
 peaks=[]
 for i in range(4):
  flat=np.flatnonzero(((diff1[:,:,i]>2)&eligible[:,:,i]).ravel())
  peak=flat[np.argsort(-diff1[:,:,i].ravel()[flat],kind="stable")[:3]]
  for n0 in peak:
   y,x=divmod(int(n0),W)
   peaks.append(dict(sample=i,x=x,y=y,prior=int(diff0[y,x,i]),remaining=int(diff1[y,x,i]),before=p0[y,x,i].tolist(),after=p1[y,x,i].tolist(),
         blender=r[y,x,i].tolist(),depth=float(z1["depth"][y,x,i]),all_samples_opaque=bool(eligible[y,x].all()),
         patch_3x3_full_coverage=bool(eligible[max(y-1,0):y+2,max(x-1,0):x+2,:].all())))
 out[k]=dict(label=label,pixel=v["pixel"],high_residual_samples=peaks,samples=[
   dict(index=i,offset=pos0[i],historical=pct(diff0[:,:,i][eligible[:,:,i]]),experimental=pct(diff1[:,:,i][eligible[:,:,i]]),
        coverage_iou_historical=iou(m0[:,:,i],bm[:,:,i],~bad[:,:,i]),coverage_iou_experimental=iou(m1[:,:,i],bm[:,:,i],~bad[:,:,i]),
        coverage_changed=int((m1[:,:,i]!=m0[:,:,i]).sum()),depth_changed=int((z0["depth"][:,:,i]!=z1["depth"][:,:,i]).sum()),
        ambiguous_alpha=int(bad[:,:,i].sum()),became_gt2=int(((diff0[:,:,i]<=2)&(diff1[:,:,i]>2)&eligible[:,:,i]).sum()),recovered_le2=int(((diff0[:,:,i]>2)&(diff1[:,:,i]<=2)&eligible[:,:,i]).sum())) for i in range(4)],
   resolve_before=pct(dist(d0,L[r.sum(axis=2)])[eligible.all(axis=2)]),resolve_after=pct(dist(d1,L[r.sum(axis=2)])[eligible.all(axis=2)]),
   resolves_vs_own_lut_differing_pixels=[int(np.any(L[b.sum(axis=2)]!=d,axis=2).sum()) for b,d in ((p0,d0),(p1,d1))],
   baseline_sample_sha=sha(before),baseline_resolved_sha=sha(br),candidate_sample_sha=sha(n),candidate_resolved_sha=sha(rr),
   blender_reference_hashes=pins,repetitions=len(cases),room="full view; includes all eligible samples; no erosion or change of criteria")
 for q in out[k]["samples"]:print(k,q["index"],q["historical"]["within2"],q["experimental"]["within2"],q["historical"]["max"],q["experimental"]["max"],q["coverage_changed"],q["depth_changed"])
(C/"Views-Metrics.json").write_text(json.dumps(out,indent=2))

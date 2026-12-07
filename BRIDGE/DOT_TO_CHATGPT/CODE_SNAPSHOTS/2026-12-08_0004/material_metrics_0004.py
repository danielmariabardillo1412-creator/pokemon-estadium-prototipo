"""Material/triangle attribution only where the ID probe preserves depth and coverage."""
from compare_reference_0004 import *
def main(d):
    k=f"{d:03}";g=W/"Frequency"/f"{k}-coverage"; ids=W/"Id4"/f"{k}-coverage"; r=W/f"Ref-{k}"
    a=json.loads((g/"Receipt.json").read_bytes());i=json.loads((ids/"Receipt.json").read_bytes())
    ref=json.loads((r/"Reference.json").read_bytes())
    lut=np.asarray(json.loads((W/"FixtureEvidence.json").read_bytes())["lut_for_sweep"],dtype="u1")
    out=[]
    for j,(aa,ii) in enumerate(zip(a["views"],i["views"],strict=True)):
        label=aa["label"]
        if label!=ii["label"] or aa["expected"]!=ii["expected"]:raise ValueError("ID source changed")
        bf=g/f"{label}.samples"; ip=ids/f"{label}.samples"
        c=read4(bf,900,650);p=read4(ip,900,650)
        fl=[]; ga=c["rgba"][:,:,:,3]
        for s in range(4):
            q=ref[4*j+s]; path=r/f"{label}-{s}.float"
            if q["sha256"]!=sha(path):raise ValueError("unverified reference")
            fl.append(np.fromfile(path,dtype="<f4").reshape(650,900,4)[::-1])
        q=np.stack(fl,axis=2);alpha=q[:,:,:,3]
        refcol=rgb(q[:,:,:,:3]/np.maximum(alpha[:,:,:,None],1.e-6))
        o=p["rgba"]; programs=o[:,:,:,0]; tri=o[:,:,:,1].astype(int)+256*o[:,:,:,2].astype(int)
        same=(c["depth"]==p["depth"])&(ga==o[:,:,:,3])
        shared=(alpha>.99999)&(ga==255)
        matched=same & shared
        candidate_res=np.fromfile(g/f"{label}.rgba",dtype="u1").reshape(650,900,4)[:,:,:3]
        ref_res=lut[refcol.sum(axis=2)]
        rows=[]
        for entry in aa["expected"]:
            x=entry["program"]; region=matched & (programs==x)
            if np.any((programs==x)&(tri>=entry["count"]//3)):raise ValueError("triangle index out of range")
            rec=dict(program=x,material=entry["material_name"],primitive=entry["primitive"],samples=[])
            for s in range(4):
                valid=region[:,:,s]; inner=valid&erode(shared[:,:,s])
                rec["samples"].append(dict(sample=s,unfiltered=stats(c["rgba"][:,:,s,:3],refcol[:,:,s],valid) if valid.any() else None,
                    inward2=stats(c["rgba"][:,:,s,:3],refcol[:,:,s],inner) if inner.any() else None))
            full=np.all(region,axis=2);trim=full&erode(np.all(shared,axis=2))
            rec.update(resolved=stats(candidate_res,ref_res,full) if full.any() else None,
                       inward2=stats(candidate_res,ref_res,trim) if trim.any() else None)
            rows.append(rec)
        item=dict(label=label,yaw=aa["yaw"],sample_buffer_sha256=sha(bf),id_buffer_sha256=sha(ip),
            rejected_depth_or_coverage=int(np.sum(shared&~same)),count_mixed_or_unattributed_resolved=int(np.sum(np.all(shared,axis=2)&~np.any(np.stack([np.all(matched&(programs==z["program"]),axis=2) for z in rows]),axis=0))),materials=rows)
        if d==10 and aa["yaw"]==180:
            item["caterpie_focal"]=dict(x=449,y=483,programs=programs[483,449].tolist(),draw_local_triangle=tri[483,449].tolist(),depth_matched=same[483,449].tolist())
        out.append(item)
    (W/f"{k}-MaterialMetrics.json").write_text(json.dumps(out,indent=2)+"\n")
    print(d,[x["rejected_depth_or_coverage"] for x in out],flush=True)

if __name__=="__main__":
    import sys
    main(int(sys.argv[1]))

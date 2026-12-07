from verify_fixture_0004 import *
def verify(d):
    k=f"{d:03}";out=W/f"{k}-coverage";r=json.loads((out/"Receipt.json").read_bytes());f=json.loads((W/"FixtureEvidence.json").read_bytes())
    proofs=json.loads((W/f"{k}-SampleWitness.json").read_bytes())
    pos=np.array(f["gpu"]["reported_offsets"]);lut=np.array(f["lut_for_sweep"],dtype=np.uint8)
    rows=[]
    for a,b in zip(r["views"],proofs,strict=True):
        label=a["label"];fp=out/(label+".samples"); target=out/(label+".rgba")
        if sha(fp)!=b["sample_sha256"] or sha(target)!=a["rgba_sha256"]:raise ValueError("unverified buffers")
        raw=read4(fp,900,650);sr=raw["rgba"]
        resolved=np.fromfile(target,dtype="u1").reshape(650,900,4)
        match=lut[sr.sum(2)]
        if not np.all(raw["xy"]==pos):raise ValueError("host sample positions changed")
        delta=match.astype(int)-resolved.astype(int)
        counts=[int((sr[:,:,i,3]>0).sum()) for i in range(4)]
        pd=raw["depth"]; mask=sr[:,:,:,3]>0
        row=dict(label=label,tick=a["tick"],draws=len(a["draws"]),coverage=counts,
            coverage_sample_xor_depth=int(np.sum(mask!=(pd<1))),
            depth_ranges=[[float(pd[:,:,i][mask[:,:,i]].min()),float(pd[:,:,i][mask[:,:,i]].max())] for i in range(4)],
            reconstructed_exact=int((delta==0).sum()),reconstructed_nonexact=int((delta!=0).sum()),delta_max=int(np.abs(delta).max()),
            hash_samples=sha(fp),hash_resolved=sha(target))
        if d==10 and a["yaw"]==180:
            row["historical_residue_coordinate"]=dict(x=449,y=483,
                actual_4x_rgba=sr[483,449].tolist(),actual_4x_depth=pd[483,449].tolist(),resolved=resolved[483,449].tolist())
        rows.append(row)
    (W/f"{k}-SampleResolve.json").write_text(json.dumps(rows,indent=2)+"\n")
    print(d,[(r["label"],r["reconstructed_nonexact"],r["coverage_sample_xor_depth"]) for r in rows],flush=True)

if __name__=="__main__":
    import sys
    verify(int(sys.argv[1]))

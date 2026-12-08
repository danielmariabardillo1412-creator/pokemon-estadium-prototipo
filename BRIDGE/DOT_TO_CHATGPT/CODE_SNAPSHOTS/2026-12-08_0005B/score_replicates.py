from score_same_binary import *
def main():
    clean=["A1","A2","A3"]; exp=["B","B2"]
    report=[]
    for f,base,m,alpha,ref in views(98):
        label=f["label"]
        def load(t):
            path=W/t/"098-coverage"/f"{label}.samples"
            a=read4(path,900,650)
            return a["rgba"].copy(),a["depth"].copy()
        a=[load(n) for n in clean];b=[load(n) for n in exp]
        elig=(alpha>.99999)&(m["rgba"][:,:,:,3]==255)
        for col,dep in a+b:elig&=(dep==m["depth"])&(col[:,:,:,3]==255)
        A=np.stack([q[0][:,:,:,:3] for q in a]).astype(np.int16)
        B=np.stack([q[0][:,:,:,:3] for q in b]).astype(np.int16)
        stableA=A.max(axis=0)-A.min(axis=0)
        stableB=B.max(axis=0)-B.min(axis=0)
        both=(stableA.max(axis=3)==0)&(stableB.max(axis=3)==0)
        different=np.abs(A[0]-B[0]).max(axis=3)
        row=dict(label=label,yaw=f["yaw"],sample_hashes={n:sha(W/n/"098-coverage"/f"{label}.samples") for n in clean+exp})
        for name,part in (("body00",m["rgba"][:,:,:,0]==1),("other",m["rgba"][:,:,:,0]!=1)):
            valid=elig&part; same=valid&both
            row[name]={"agreed_depth_opaque":int(valid.sum()),"exactly_repeatable":int(same.sum()),
                "stable_AB_beyond2":int((same&(different>2)).sum()),
                "stable_AB_decoded_max":int(different[same].max()),
                "before_matched":stats(A[0],ref,same),"after_matched":stats(B[0],ref,same)}
        report.append(row)
        print(f["yaw"],[(k,x["exactly_repeatable"],x["stable_AB_beyond2"]) for k,x in row.items() if k in ("body00","other")],flush=True)
    (W/"KrabbyReplicates.json").write_text(json.dumps(report,indent=2)+"\n")
if __name__=="__main__":main()

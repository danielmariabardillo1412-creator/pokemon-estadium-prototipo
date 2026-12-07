from residues_0005 import *
def main():
    report=[]
    for f,a,m,alpha,ref in views(98):
        lbl=f["label"]
        b=read4(W/f"E/098-coverage/{lbl}.samples",900,650)
        c=read4(W/f"Body00/098-coverage/{lbl}.samples",900,650)
        xd=b["rgba"][:,:,:,:3];xe=c["rgba"][:,:,:,:3]
        valid=(b["depth"]==c["depth"])&(a["depth"]==b["depth"])&(b["depth"]==m["depth"])&(m["rgba"][:,:,:,3]==255)&(alpha>.99999)
        valid&=(b["rgba"][:,:,:,3]==255)&(c["rgba"][:,:,:,3]==255)
        target=valid&(m["rgba"][:,:,:,0]==1)
        other=valid & ~target
        old=stats(xd,ref,target);new=stats(xe,ref,target)
        r=dict(label=lbl,yaw=f["yaw"],before=old,after=new,
               other_comparable_samples=int(other.sum()),other_rgb_changes=int(np.any(xd!=xe,axis=3)[other].sum()), other_delta=stats(xd,xe,other), other_before=stats(xd,ref,other),other_after=stats(xe,ref,other))
        report.append(r);print(lbl,old["within_2"],new["within_2"],r["other_rgb_changes"])
    (W/"098-Body00-Ablation.json").write_text(json.dumps(report,indent=2)+"\n")
if __name__=="__main__":main()

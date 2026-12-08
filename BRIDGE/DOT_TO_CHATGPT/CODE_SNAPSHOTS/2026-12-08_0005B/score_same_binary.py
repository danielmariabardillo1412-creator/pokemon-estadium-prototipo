from pathlib import Path
import sys,json
import numpy as np
W=Path(__file__).parent
P=W.parent/"Stadium03C-0005"
sys.path.insert(0,str(P))
from residues_0005 import views,read4,read,sha,stats

def main():
    out=[]
    roots=[W/n/"098-coverage" for n in ("A1","B","A2")]
    receipts=[read(r/"Receipt.json") for r in roots]
    for k in ("dll","host","shader","geometry"):
        pins=[x["pins"].get(k) for x in receipts]
        if len(set(pins))!=1:raise ValueError("variant changed "+k)
    for j,(f,base,m,alpha,ref) in enumerate(views(98)):
        label=f["label"];paths=[x/f"{label}.samples" for x in roots];data=[read4(p,900,650) for p in paths]
        a,b,c=data
        draw=[q["views"][j]["draws"] for q in receipts]
        for (x,y,z) in zip(*draw,strict=True):
            for glyph in ("binding","material","program","count","primitive","indexed"):
                if not x[glyph]==y[glyph]==z[glyph]:raise ValueError("variant changed draw identity")
        equivalent=(a["depth"]==b["depth"])&(a["depth"]==c["depth"])&(a["depth"]==m["depth"])
        eligible=(alpha>.99999)&equivalent&(m["rgba"][:,:,:,3]==255)
        eligible&=(a["rgba"][:,:,:,3]==255)&(b["rgba"][:,:,:,3]==255)&(c["rgba"][:,:,:,3]==255)
        ar,br,cr=(r["rgba"][:,:,:,:3] for r in data)
        x=np.max(np.abs(ar.astype(int)-br),axis=3)
        y=np.max(np.abs(ar.astype(int)-cr),axis=3)
        target=eligible&(m["rgba"][:,:,:,0]==1)
        other=eligible&~target
        def scope(mask):
            return dict(comparable=int(mask.sum()),before=stats(ar,ref,mask),after=stats(br,ref,mask),
                         AB_changed=int((mask&(x!=0)).sum()),AA_changed=int((mask&(y!=0)).sum()),
                         AB_changes_beyond_2=int((mask&(x>2)).sum()),AA_changes_beyond_2=int((mask&(y>2)).sum()),
                         AB_max=int(x[mask].max()),AA_max=int(y[mask].max()))
        result=dict(label=label,yaw=f["yaw"],sample_hashes=[sha(p) for p in paths],target=scope(target),other=scope(other))
        out.append(result)
        print(f["yaw"],[(k,round(v["before"]["within_2"],6),round(v["after"]["within_2"],6),v["AB_changed"],v["AA_changed"]) for k,v in result.items() if k in ("target","other")],flush=True)
    (W/"KrabbyRuntime.json").write_text(json.dumps(out,indent=2)+"\n")
if __name__=="__main__":main()

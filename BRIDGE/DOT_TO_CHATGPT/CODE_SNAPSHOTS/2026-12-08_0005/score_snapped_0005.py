from residues_0005 import *
from PIL import Image
def main():
    out=[]
    for f,a,m,alpha,ref in views(10):
        label=f["label"]
        b=read4(W/f"E/010-coverage/{label}.samples",900,650)
        c=read4(W/f"Snapped/E/010-coverage/{label}.samples",900,650)
        common=(b["rgba"][:,:,:,3]==255)&(c["rgba"][:,:,:,3]==255)&(alpha>.99999)
        before=[];after=[]
        for i in range(4):
            q=erode(common[:,:,i]);before.append(stats(b["rgba"][:,:,i,:3],ref[:,:,i],q))
            after.append(stats(c["rgba"][:,:,i,:3],ref[:,:,i],q))
        d=dict(label=label,yaw=f["yaw"],samplelevel=before,snapped=after,
               different_color_bytes=int(np.sum(b["rgba"]!=c["rgba"])),depth_diff=int(np.sum(b["depth"]!=c["depth"])))
        out.append(d);print(label,[round(100*x["within_2"],3) for x in before],[round(100*x["within_2"],3) for x in after],flush=True)
    (W/"010-Snapped.json").write_text(json.dumps(out,indent=2)+"\n")
if __name__=="__main__":main()

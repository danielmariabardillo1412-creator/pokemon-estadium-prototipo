from residues_0005 import *
def main(d):
    k=f"{d:03}";out=[]
    for j,r in enumerate(read(W/"Strata.json")[k]):
        lbl=r["label"];q=W/f"SameInvocation/Trace/same/{k}-coverage/{lbl}.samples"
        a=read4(q,900,650)
        rows=[]
        for p in r["points"]:
            x,y,i=p["x"],p["y"],p["sample"];v=a[y,x,i]
            rows.append(dict(x=x,y=y,sample=i,red_sample_level_grad=v["rgba"][:3].tolist(),
                           depth_match=float(v["depth"])==p["raw_depth"],reference_red=p["blender"][0]))
        out.append(dict(label=lbl,yaw=r["yaw"],sample_buffer_sha256=sha(q),points=rows))
    (W/f"{k}-SameInvocation.json").write_text(json.dumps(out,indent=2)+"\n")
    for x in out:print(d,x["yaw"],x["points"][:1],flush=True)
if __name__=="__main__":main(int(sys.argv[1]))

from residues_0005 import *
from PIL import Image,ImageFilter
def main(d,compare_level=False):
    k=f"{d:03}";rows=[]
    cases=("DE" if d==10 else "BE") if compare_level else ("ABCD" if d==10 else "AB")
    roots={z:W/z/f"{k}-coverage" for z in cases}
    one={z:read(p/"Receipt.json") for z,p in roots.items()}
    lut=np.asarray(read(P/"FixtureEvidence.json")["lut_for_sweep"],dtype="u1")
    card=Image.new("RGB",(250*(len(cases)+2),4*190),(20,21,24))
    for j,(f,a,id_,alpha,ref) in enumerate(views(d)):
        label=f["label"]; frames={z:one[z]["views"][j] for z in cases}
        for z,g in frames.items():
            if g["label"]!=label or g["expected"]!=f["expected"]:raise ValueError("variant changed inventory")
            if [x["binding"] for x in g["draws"]]!=[x["binding"] for x in f["draws"]]:raise ValueError("variant changed camera")
        loaded={z:read4(p/f"{label}.samples",900,650) for z,p in roots.items()}
        ar={z:b["rgba"] for z,b in loaded.items()}
        base=(alpha>.99999)&(id_["rgba"][:,:,:,3]==255)
        same_depth=np.logical_and.reduce([b["depth"]==id_["depth"] for b in loaded.values()])
        support=np.logical_and.reduce([b[:,:,:,3]==255 for b in ar.values()])
        common=base & support
        inner=np.stack([erode(common[:,:,i]) for i in range(4)],axis=2)
        r=np.all(common,axis=2);ri=erode(r)
        ref_resolved=lut[ref.sum(axis=2)]
        stat={}
        for i,z in enumerate(cases):
            e=ar[z][:,:,:,:3]
            resolved=np.fromfile(roots[z]/f"{label}.rgba",dtype="u1").reshape(650,900,4)[:,:,:3]
            p=stats(resolved,ref_resolved,r);q=stats(resolved,ref_resolved,ri)
            m=[]
            for tag in frames[z]["expected"]:
                actual=common&same_depth&(id_["rgba"][:,:,:,0]==tag["program"])
                m.append(dict(material=tag["material_name"],program=tag["program"],samples=[
                    dict(s=t,unfiltered=stats(e[:,:,t],ref[:,:,t],actual[:,:,t]) if actual[:,:,t].any() else None,
                    inward2=stats(e[:,:,t],ref[:,:,t],actual[:,:,t]&inner[:,:,t]) if (actual[:,:,t]&inner[:,:,t]).any() else None)
                    for t in range(4)]))
            stat[z]=dict(samples=[dict(s=t,unfiltered=stats(e[:,:,t],ref[:,:,t],common[:,:,t]),inward2=stats(e[:,:,t],ref[:,:,t],inner[:,:,t])) for t in range(4)],
                resolved_unfiltered=p,resolved_inward2=q,excluded_by_erosion=int(r.sum()-ri.sum()),materials=m,
                observed_material_bindings=frames[z]["draws"],hashes=dict(samples=sha(roots[z]/f"{label}.samples"),resolved=frames[z]["rgba_sha256"]))
            card.paste(Image.fromarray(resolved).resize((250,180)),(i*250,190*j))
        card.paste(Image.fromarray(ref_resolved).resize((250,180)),(len(cases)*250,190*j))
        last=np.fromfile(roots[cases[-1]]/f"{label}.rgba",dtype="u1").reshape(650,900,4)[:,:,:3]
        delta=np.minimum(255,24*np.max(abs(last.astype(int)-ref_resolved.astype(int)),axis=2)).astype("u1")
        card.paste(Image.fromarray(delta*r).convert("RGB").resize((250,180)),((len(cases)+1)*250,190*j))
        f=lambda z:stat[z]["resolved_inward2"]["within_2"]
        interactions=None if d!=10 or compare_level else dict(sample=f("B")-f("A"),texture=f("C")-f("A"),interaction=f("D")-f("B")-f("C")+f("A"))
        rows.append(dict(label=label,yaw=frames[cases[0]]["yaw"],variants=stat,interaction=interactions,
            rejected_material_depth=int((common&~same_depth).sum())))
        print(d,label,[(z,round(100*f(z),2)) for z in cases],flush=True)
    (W/f"{k}-Matrix{'-Level' if compare_level else ''}.json").write_text(json.dumps(rows,indent=2)+"\n")
    dst=W/"Contactos_LOCAL";dst.mkdir(exist_ok=True)
    card.save(dst/f"{k}{'-Level' if compare_level else ''}.png")
if __name__=="__main__":main(int(sys.argv[1]),"--level" in sys.argv)

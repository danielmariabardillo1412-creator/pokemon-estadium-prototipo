"""Trace measured Caterpie maximum to competing source hits, without asset edits."""
from verify_fixture_0004 import *
import os,sys
B=Path(os.environ["TEMP"])/"Stadium03C-0003"
sys.path.insert(0,str(B))
from trace_uv_010_0003 import decode_srgb,encode_srgb
from filter_order_0003 import bilinear
from instrument_0003 import DATA,read
from PIL import Image

def main():
    stats=read(W/"Baseline.json")
    q=read(B/"010-Metrics.json")["views"][3]
    assert q["yaw"]==180
    m=np.asarray(q["camera"]["blender_view_projection"])
    doc=read(DATA/"Phase03C/ChannelDiagnosis/010.json")
    name,o=next(iter(doc["objects"].items()));o=o["original"]
    points=np.c_[o["world"],np.ones(len(o["world"]))]
    tr=np.asarray(o["triangles"]);l=o["layers"]["Attribute"];uv=np.asarray(l["coordinates"])[np.asarray(l["triangle_loops"])]
    an=read(B/"010-FilterOrder.json").get("atlas_sha256") or read(B/"010-UVLandmarks.json")["atlas_sha256"]
    atlas=DATA/"Phase03/Models/010/f6d4da131d92f7be"/(an+".png")
    assert sha(atlas)==an
    with Image.open(atlas) as im: a=np.array(im)
    v=points@m
    z=.5*(v[:,2]/v[:,3]+1);screen=((v[:,:2]/v[:,3,None])*[.5,-.5]+.5)*[900,650]
    ss=screen[tr]; d=z[tr]; w=v[tr,3]; origin=ss[:,0]
    ab=ss[:,1]-origin;ac=ss[:,2]-origin;det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
    capture=read4(W/"010-coverage/3_0.samples",900,650)
    offsets=read(W/"FixtureEvidence.json")["gpu"]["reported_offsets"]
    cpu=[]
    for p in stats["maxima_112"]:
        for i,(dx,dy) in enumerate([[0,0],*offsets],-1):
            t=np.array([p["x"]+.5+dx,p["y"]+.5+dy])-origin
            u=(t[:,0]*ac[:,1]-t[:,1]*ac[:,0])/np.where(det==0,np.nan,det)
            vv=(ab[:,0]*t[:,1]-ab[:,1]*t[:,0])/np.where(det==0,np.nan,det)
            bb=np.c_[1-u-vv,u,vv];sel=np.where(np.min(bb,axis=1)>=-1e-8)[0]
            zs=(bb[sel]*d[sel]).sum(1)
            rows=[]
            for j in sel[np.argsort(zs)[:8]]:
                b=bb[j]/w[j];b/=b.sum();uu,yy=b@uv[j];f=[1-abs((2*uu)%2-1),1-yy]
                h0,w0=a.shape[:2];xy=np.asarray(f)*[w0,h0]-.5
                ix,iy=np.floor(xy).astype(int);sx,sy=xy-[ix,iy]
                taps=[]
                for x,y,n in ((ix,iy,(1-sx)*(1-sy)),(ix+1,iy,sx*(1-sy)),(ix,iy+1,(1-sx)*sy),(ix+1,iy+1,sx*sy)):
                    x,y=x%w0,y%h0;taps.append(dict(x=int(x),y=int(y),weight=float(n),rgba=a[y,x].tolist()))
                math_=bilinear(a[:,:,:3]/255.,f)
                rows.append(dict(object=name,source_triangle=int(j),material=o["materials"][j],screen_depth=float((bb[j]*d[j]).sum()),uv=[float(uu),float(yy)],
                     transformed_uv=list(map(float,f)),barycentric=b.tolist(),taps=taps,encoded_first=np.rint(math_*255).astype(int).tolist(),
                     post_decode=decode_srgb(math_).tolist(),linear_first=np.rint(encode_srgb(bilinear(decode_srgb(a[:,:,:3]/255),f))*255).astype(int).tolist()))
            rec=dict(x=p["x"],y=p["y"],sample=None if i==-1 else i,reference_cpu_hits=rows)
            if i>=0:
                g=capture[p["y"],p["x"],i];rec.update(dx_rgba=g["rgba"].tolist(),dx_depth=float(g["depth"]))
            else: rec.update(reproduced_1x=p)
            cpu.append(rec)
    (W/"CaterpieTrace.json").write_text(json.dumps(cpu,indent=2)+"\n")
    for x in cpu:print(x["sample"],x.get("dx_rgba"),[(r["source_triangle"],r["material"],r["screen_depth"],r["encoded_first"]) for r in x["reference_cpu_hits"][:4]])
if __name__=="__main__":main()

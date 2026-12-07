from verify_fixture_0004 import *
from color_profile_0004 import *
import os
def decode(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def main():
    q=json.loads((W/"TextureFixture.json").read_bytes())
    a=np.asarray(q["source"]).reshape(2,4)/255.
    selectors=[(0,0),(0,1),(1,1),(1,0),(1,1)]
    params=[Profile("SRGB","LINEAR","BEFORE_FILTER","LINEAR","REPEAT","CLAMP","MIP_0","STRAIGHT","synthetic"),
        Profile("SRGB","ENCODED","AFTER_FILTER","LINEAR","REPEAT","CLAMP","MIP_0","STRAIGHT","synthetic"),
        Profile("LINEAR","LINEAR","NONE","LINEAR","REPEAT","CLAMP","MIP_0","STRAIGHT","synthetic")]
    errors=[]
    for i,(r,p) in enumerate(zip(q["routes"],params,strict=True)):
        expect=format_ref(a,selectors,i)
        err=np.abs(np.array(r["samples"])-expect)
        if r["srv"]!=select(p)[0] or err[:,:3].max()>.002 or err[:,3].max()>1e-6:raise ValueError("fixture transfer mismatch")
        errors.append(dict(spec=vars(p),max_rgb=float(err[:,:3].max()),max_alpha=float(err[:,3].max()),centers_and_midpoints=expect.tolist()))
    mid=[x["samples"][1][0] for x in q["routes"]]
    if min(abs(mid[i]-mid[j]) for i,j in [(0,1),(0,2),(1,2)])<.05:raise ValueError("fixture not discriminatory")
    (W/"TextureFixtureVerified.json").write_text(json.dumps(dict(pass_all=True,gpu=q,errors=errors,source_sha256=sha(W/"texture_fixture_0004.cpp")),indent=2)+"\n")
    b=Path(os.environ["TEMP"])/"Stadium03C-0002/C"
    out={}
    experiment=json.loads((W/"experiment_profile_0004.json").read_bytes())
    if experiment["profile"]!="SRGB_ENCODED_AFTER":raise ValueError("unapproved diagnostic profile")
    for d,name in ((10,"010_FittedGPU"),(11,"011_FittedGPU"),(98,"KrabbyGPU_FitFlags")):
        m=json.loads((b/name/"TextureBindings.json").read_bytes()); rows=[]
        candidate=(experiment["coverage_source"]==f"{d:03}")
        if candidate and (len(m)!=experiment["verified_binding_set"] or any(len(z["textures"])!=1 or z["textures"][0]["color_space"]!="sRGB" for z in m)): raise ValueError("explicit experimental case changed")
        for bind in m:
            for j,x in enumerate(bind["textures"]):
                meta=image_metadata(x)
                try:select(Profile(**meta));raise RuntimeError("unverified profile selected")
                except ValueError:pass
                override="UNKNOWN"
                # Experiment metadata for precisely the attested binding set; never auto-infer from its name or hash.
                if candidate:
                    override="SRGB_ENCODED_AFTER"
                rows.append(dict(material=bind["name"],slot=j,source_texture_sha256=x["sha256"],
                  source_metadata=meta,automatic_profile="BLOCKED",audit_override=override))
        out[f"{d:03}"]=rows
    (W/"BindingProfiles.json").write_text(json.dumps(out,indent=2)+"\n")
    print("Three texture routes validated:",mid)
def format_ref(a,selectors,i):
    v=a.copy()
    if i==0:v[:,:3]=decode(v[:,:3])
    out=np.array([(v[x]+v[y])/2 for x,y in selectors])
    if i==1:out[:,:3]=decode(out[:,:3])
    return out
if __name__=="__main__":main()

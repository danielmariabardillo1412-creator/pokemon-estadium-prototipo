from pathlib import Path
import numpy as np,json,hashlib
W=Path(__file__).parent
DT=np.dtype([("rgba","u1",(4,)),("depth","<f4"),("xy","<f4",(2,))])
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read4(p,w,h):
    a=np.fromfile(p,dtype=DT)
    if a.size!=w*h*4:raise ValueError("truncated samples")
    return a.reshape(h,w,4)
def coverage(positions):
    x=positions[:,0]+.5;y=positions[:,1]+.5
    k=(np.arange(16)+.5)/16
    k2=(np.arange(32)+.5)/16
    return np.concatenate([x<k[:,None],y<k[:,None],x+y<k2[:,None]])
def main():
    q=json.loads((W/"GPU.json").read_bytes());w,h=q["width"],q["height"]
    data=(W/"Fixture.bin").read_bytes();m=w*h*4
    if len(data)!=18*m:raise ValueError("fixture byte contract")
    one=np.frombuffer(data[:m],dtype=np.uint8).reshape(h,w,4)
    raw=np.frombuffer(data[m:17*m],dtype=DT).reshape(h,w,4)
    resolved=np.frombuffer(data[17*m:],dtype=np.uint8).reshape(h,w,4)
    pos=np.asarray(q["reported_offsets"])
    if pos.shape!=(4,2) or len(np.unique(pos,axis=0))!=4 or not np.all(raw["xy"]==pos):
        raise ValueError("inconsistent individual sample positions")
    if not np.array_equal(one[0,:64,3]>0,coverage(np.array([[0,0]]))[:,0]):
        raise ValueError("1x control failed")
    if not np.array_equal(raw["rgba"][0,:64,:,3]>0,coverage(pos)):
        raise ValueError("4x independent edge control failed")
    if not np.array_equal(raw["depth"][0,:64],np.where(coverage(pos),.25,1.)):
        raise ValueError("depth fixture failed")
    sums=raw["rgba"].sum(axis=2)
    # Derive a table on a complete sweep, then test on distinct distributions.
    vals=resolved[2,:1021,0]
    if not np.array_equal(sums[2,:1021,0],np.arange(1021)):raise ValueError("incomplete swatch sweep")
    # Verify a conservative formula against independent random mixed RGB/alpha.
    pred=vals[sums]
    diff=pred!=resolved
    independent=int(np.count_nonzero(diff[[0,1,3,4]]))
    tuples={}
    for y,x,c in zip(*np.where(diff),strict=True):
        if len(tuples)<48:tuples[f"{y}/{x}/{c}"]=dict(samples=raw["rgba"][y,x,:,c].tolist(),sum=int(sums[y,x,c]),lut=int(pred[y,x,c]),actual=int(resolved[y,x,c]))
    r=dict(gpu=q,unit_fixture_sha256=sha(W/"Fixture.bin"),fixture_shader_sha256=sha(W/"msaa_fixture_0004.cpp"),
      hardware_position_evidence="Texture2DMS.GetSamplePosition and independent 64 coordinate edge cuts per sample",
      coverage_checks=64*5,depth_checks=64*4,alpha_examples=[int(resolved[1,i,3]) for i in range(5)],
      lut_matches=int(np.count_nonzero(~diff)),lut_mismatches=int(np.count_nonzero(diff)),
      differently_distributed_mismatches=independent,distribution_counterexamples=tuples,lut_for_sweep=vals.tolist())
    (W/"FixtureEvidence.json").write_text(json.dumps(r,indent=2)+"\n")
    print({k:v for k,v in r.items() if k not in ("distribution_counterexamples","lut_for_sweep")})
if __name__=="__main__":main()

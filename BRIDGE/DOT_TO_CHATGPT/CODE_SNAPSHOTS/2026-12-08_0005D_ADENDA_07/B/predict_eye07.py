"""Compare the two filtering orders at the seven fixed GPU UVs, no GPU execution."""
import sys,json,hashlib
from pathlib import Path
C=Path(__file__).resolve().parent
P=C.parent.parent
PREV=P/"Stadium03C-0005D-Adenda06"
TARGETS={(321,269,0):92,(333,278,0):36,(328,275,1):73,(333,278,1):36,(334,278,2):36,(329,275,3):72,(329,275,2):72}
CONTROLS={"010":(379,166,3),"011":(315,303,3)}
SHA=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
READ=lambda p: json.loads(p.read_bytes())
def at(row):return tuple(row['point'][k] for k in ('x','y','sample'))
def decode(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def enc(v):return 12.92*v if v<=.0031308 else (1.055*v**(1/2.4)-.055)
def err(a,b):return [abs(x-y) for x,y in zip(a,b)]
def prediction():
    p=PREV/"Results-Public.json"
    assert SHA(p)=="4ebfaa1d789ae8a99e5a3f4c2ddd71c7263a7da147bed7c104884880948c10dd"
    data=READ(p); res=[]
    for q in data["011"]["rows"]:
        xy=at(q)
        if xy not in TARGETS:continue
        assert q["stage"]=="COLORSPACE" and q["gpu_triangle"]==TARGETS[xy]
        t=q["gpu_taps_reconstructed"]; tex=t["encoded_filtered"]
        out=[decode(x)*tex[3] for x in tex[:3]]+[1.]
        e=q["blender_fixed_gpu_uv_base"]["base_linear"]
        read=round_rgba(out)
        ref=q["blender_fixed_gpu_uv_rgb"]
        res.append(dict(sample=xy,triangle=TARGETS[xy],uv=q["gpu"]["side"]["uv"][:2],A_previous_observed=dict(RT0=q["gpu"]["rgba"],base=q["gpu"]["side"]["material_base"],Base_delta=err(q["gpu"]["side"]["material_base"],e),RT0_delta=err(q["gpu"]["rgba"],ref+[255])),B_CPU_predicted=dict(filtered_UNORM=tex,decoded_Base=out,RT0=read,Base_delta=err(out,e),RT0_delta=err(read,ref+[255])),blender_at_GPU_UV=dict(Base=e,RT0=ref+[255])))
    assert len(res)==7
    return dict(status="prediction_only_not_GPU",source_sha256=SHA(p),criterion=1/255,results=res)
def round_rgba(lin):return [round(255*enc(q)) for q in lin[:3]]+[round(255*lin[3])]
if __name__=="__main__":
    out=prediction()
    (C/"LineB-CPU.json").write_text(json.dumps(out,indent=2)+"\n")
    for d in out["results"]:print(d["sample"],d["A_previous_observed"]["RT0"],d["B_CPU_predicted"]["RT0"],d["blender_at_GPU_UV"]["RT0"],max(d["B_CPU_predicted"]["Base_delta"]))

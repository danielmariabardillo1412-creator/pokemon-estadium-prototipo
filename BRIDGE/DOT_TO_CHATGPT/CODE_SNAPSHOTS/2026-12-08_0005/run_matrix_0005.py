"""Factorial 2x2 on the attested control only; never modify production."""
import os,sys,json,shutil
from pathlib import Path
W=Path(__file__).parent
P=W.parent/"Stadium03C-0004"
B=Path(os.environ["TEMP"])/"Stadium03C-0003"
sys.path[:0]=[str(P),str(B)]
import instrument_0003 as base
from instrument_0003 import one,read
from sample_frequency_0004 import per_sample,shader_profile
from run_audit_0003 import capture

def run(d,letter):
    if letter not in "ABCD" or (d!=10 and letter in "CD"):raise ValueError("outside authorized matrix")
    dest=W/letter;dest.mkdir(exist_ok=True)
    if not (dest/"Host").exists():shutil.copytree(P/"Host",dest/"Host")
    s=read(P/"TextureFixtureVerified.json")
    if not s["pass_all"]:raise ValueError("unverified profile")
    load=base.dll_source
    def patch(t):
        t=load(t)
        if letter in "BD":t=per_sample(t)
        if letter in "CD":
            t=one(t,'desc.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;',
                         'desc.Format=DXGI_FORMAT_R8G8B8A8_UNORM;')
        return t
    base.dll_source=patch
    loc=dest/f"Build{d:03}"
    prior=(P/f"Build{d:03}" if letter=="A" else P/f"Frequency/Build{d:03}" if (letter=="B" and d!=10) or letter=="D" else None)
    if prior:
        loc.mkdir()
        for f in ("Pin.json","audit.dll"):
            shutil.copyfile(prior/f,loc/f)
        shutil.copytree(prior/"raw",loc/"raw")
    else:(loc/"Pin.json").write_text(json.dumps(base.build_dll(d,loc,shader_transform=shader_profile if letter=="C" else None)))
    capture(d,"coverage",bundle=dest)
if __name__=="__main__":run(int(sys.argv[1]),sys.argv[2])

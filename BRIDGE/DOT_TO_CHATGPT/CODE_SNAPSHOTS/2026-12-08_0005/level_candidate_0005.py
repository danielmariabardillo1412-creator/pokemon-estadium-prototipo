"""Ablation: replace implicit sampling with level 0 in verified one-mip diagnostic bindings."""
from run_matrix_0005 import *
from trace_shader_0005 import split_sample

def force(text):
    for name in ("baseTex","emTex","mrTex","nTex","aoTex","coatTex","coatRTex","coatNTex"):
        token=name+".Sample(";cursor=0
        while (start:=text.find(token,cursor))!=-1:
            end=split_sample(text,start+len(token))
            text=text[:end]+",0"+text[end:]
            text=text[:start]+name+".SampleLevel("+text[start+len(token):]
            cursor=end+7
    return text

def main(d):
    src=P/f"Frequency/Build{d:03}"
    loc=W/"E";loc.mkdir(exist_ok=True)
    target=loc/f"Build{d:03}"
    tx=(src/"native_audit.cpp").read_text()
    if 'desc.MipLevels=1;desc.ArraySize=1;desc.Format=' not in tx:raise ValueError("one mip profile not proven")
    encoded=d==10
    load=base.dll_source
    def variant(t):
        t=per_sample(load(t))
        if encoded:
            t=one(t,'desc.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;',
                         'desc.Format=DXGI_FORMAT_R8G8B8A8_UNORM;')
        return t
    base.dll_source=variant
    if not (loc/"Host").exists():shutil.copytree(P/"Host",loc/"Host")
    pin=base.build_dll(d,target,shader_transform=lambda s:force(shader_profile(s) if encoded else s))
    (target/"Pin.json").write_text(json.dumps(pin))
    capture(d,"coverage",bundle=loc)
if __name__=="__main__":main(int(sys.argv[1]))

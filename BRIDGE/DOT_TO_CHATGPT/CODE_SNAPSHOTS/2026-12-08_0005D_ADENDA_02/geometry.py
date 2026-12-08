"""Focal CPU predictions for retained triangle IDs, without claiming GPU ownership."""
import json,re,sys
from pathlib import Path
C=Path(__file__).parent
P=C.parent/'Stadium03C-0005D'
sys.path.insert(0,str(P))
k=sys.argv[1]
f=C/k/'Minimum.json'
minset=json.loads(f.read_bytes())['retained']
s=(P/'point_0005d.py').read_text(encoding='utf-8-sig')
s=s.replace('nominees={10:{6:{98,108}},11:{2:{148,76}}}[d].get(ex[\'program\'],set())',f"nominees={{10:{{6:set({minset!r})}},11:{{2:set({minset!r})}}}}[d].get(ex['program'],set())")
s=s.replace("(C/f'PointCPU-{k}.json').write_text","(Path("+repr(str(C/k/"Geometry.json"))+")).write_text")
m={'__name__':'audit_geometry','__file__':str(P/'point_0005d.py')}
exec(compile(s,'diagnostic geometry','exec'),m)
m['run'](int(k))

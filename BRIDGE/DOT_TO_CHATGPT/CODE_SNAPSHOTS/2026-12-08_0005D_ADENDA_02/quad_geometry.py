import sys
from pathlib import Path
C=Path(__file__).parent
P=C.parent/'Stadium03C-0005D'
sys.path.insert(0,str(P))
k=sys.argv[1]
s=(P/'point_0005d.py').read_text(encoding='utf-8-sig')
s=s.replace("if min(raw)<-.03 and not is_candidate:continue","if min(raw)<-.03 and not is_candidate and all(min(bary(np.array([x+.5+dx,y+.5+dy])))<-.001 for dx,dy in [(-.125,-.375),(.375,-.125),(-.375,.125),(.125,.375)]):continue")
s=s.replace("(C/f'PointCPU-{k}.json').write_text","(Path("+repr(str(C/k/"QuadGeometry.json"))+")).write_text")
m={'__name__':'audit_geometry','__file__':str(P/'point_0005d.py')}
exec(compile(s,'diagnostic geometry','exec'),m)
m['run'](int(k))

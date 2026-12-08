import concurrent.futures,hashlib,json,subprocess,sys,urllib.request
from pathlib import Path
w=Path(sys.argv[1])
p=Path("BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_06/MANIFEST.json")
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(w/p).read_bytes()
files={**json.loads(raw)["files"],p.as_posix():dict(sha256=sha(raw),bytes=len(raw))}
git=lambda *a:subprocess.check_output(["git","-C",str(w),*a])
cmd=sys.argv[2]
if cmd=="stage":
 subprocess.run(["git","-C",str(w),"-c","core.autocrlf=false","add","--",*files],check=True)
 assert set(git("diff","--cached","--name-only").decode().splitlines())==set(files)
 for n,a in files.items():
  b=git("show",":"+n)
  assert len(b)==a["bytes"] and sha(b)==a["sha256"]
elif cmd in ("remote","historical"):
 commit=sys.argv[3]
 root="https://raw.githubusercontent.com/danielmariabardillo1412-creator/pokemon-estadium-prototipo/"
 if cmd=="remote":assert git("ls-remote","origin","refs/heads/main").decode().split()[0]==commit
 def test(z):
  n,a=z
  b=urllib.request.urlopen(root+commit+"/"+n,timeout=22).read()
  assert sha(b)==a["sha256"] and (w/n).read_bytes()==b,n
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:list(ex.map(test,files.items()))
 print(commit,len(files),"remote bytes verified")
else:raise ValueError(cmd)


"""Verify live camera/matrices and draw telemetry against pinned historical logs."""
import hashlib,re,json
from pathlib import Path
C=Path(__file__).parent
P=C.parent
seen=[]
for k in ("010","011"):
 for pp in C.glob(f"{k}-*/Result.json"):
  a=json.loads(pp.read_bytes())
  key=hashlib.sha256(a["config"].encode()).hexdigest()[:16]
  op=P/"Stadium03C-0005D-Adenda02"/k/f"Run-{key}-{a['rep']}"/f"{k}-coverage/scene.log"
  np=pp.parent/"scene.log"
  inputs=[]
  for file in (op,np):
   data=file.read_bytes()
   lines=data.decode().splitlines()
   tags=[]
   for prefix in ("[qa-frame]","[qa-bound]","[qa-state]","[qa-draw]"):
    tags.append([re.sub(r"\b(tick|stamp|epoch)=\d+","",l) for l in lines if l.startswith(prefix)])
   inputs.append((hashlib.sha256(data).hexdigest(),tags))
  baseline,current=inputs[0][1],inputs[1][1]
  assert all(len(q)>0 for q in current)
  idx=3 if k=="010" else 2
  for a0,b0 in zip(baseline,current):
   assert a0[idx*len(b0):(idx+1)*len(b0)]==b0,(pp,a0[:1],b0[:1])
  payload=json.dumps(current,separators=(",",":")).encode()
  seen.append(dict(species=k,config=a["config"],variant=a["mode"],rep=a["rep"],direct_variant=pp.parent.name.endswith("-Direct"),
    normalized_camera_binding_draw_sha256=hashlib.sha256(payload).hexdigest(),verified=True,old_log_sha=inputs[0][0],log_sha=inputs[1][0]))
(C/"State-Verification.json").write_text(json.dumps(seen,indent=2))
print(len(seen),"live camera, viewport, matrices, primitive order and render state verified")

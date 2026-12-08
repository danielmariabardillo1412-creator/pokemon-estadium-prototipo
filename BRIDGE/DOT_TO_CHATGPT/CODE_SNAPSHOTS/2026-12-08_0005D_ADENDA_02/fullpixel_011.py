"""Read four-sample witness for Metapod's original, neutral clone and retained set."""
import hashlib, json, struct
from pathlib import Path
C=Path(__file__).parent
P=C/"011"
m=json.loads((P/"Minimum.json").read_bytes())
k="keep:"+",".join(map(str,m["retained"]))
assert m["one_minimal"]
def four(config,rep):
    digest=hashlib.sha256(config.encode()).hexdigest()[:16]
    base=P/f"Run-{digest}-{rep}/011-coverage"
    with (base/"2_0.samples").open("rb") as h:
        h.seek((288*900+322)*64)
        samples=list(struct.iter_unpack("<4B3f",h.read(64)))
    with (base/"2_0.rgba").open("rb") as h:
        h.seek((288*900+322)*4)
        resolve=list(h.read(4))
    return dict(samples=samples,resolve=resolve)
rows={a:[four(a,i) for i in range(3)] for a in ("original","clone",k)}
assert all(v==rows["original"][0] for group in rows.values() for v in group)
(P/"FullPixel.json").write_text(json.dumps(rows,indent=2)+"\n")
print(rows["original"][0])

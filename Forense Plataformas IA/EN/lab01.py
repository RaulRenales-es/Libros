import hashlib
from common import *

lines = []
for a in sorted(x for x in EV.rglob("*") if x.is_file()):
    h = hashlib.sha256(a.read_bytes()).hexdigest()
    lines.append(f"{h}  {a.relative_to(EV).as_posix()}")
    short = a.relative_to(EV).as_posix()
    if len(short) > 44:
        short = short[:22] + "…" + short[-21:]
    print(h[:12], short)
record = "\n".join(lines) + "\n"
Path("manifest.txt").write_bytes(record.encode())
print("Manifest hash:",
      hashlib.sha256(record.encode()).hexdigest()[:24])
for f in read_json("chatgpt", "export_manifest.json")["files"]:
    current = (EV / "chatgpt" / f["path"]).stat().st_size
    print("OK " if current == f["size"] else "BAD", f["path"], current)

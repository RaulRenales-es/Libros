import hashlib
from common import *

lines = []
for a in sorted(x for x in EV.rglob("*") if x.is_file()):
    h = hashlib.sha256(a.read_bytes()).hexdigest()
    name = a.relative_to(EV).as_posix()
    lines.append(f"{h}  {name}")
    print(h[:12], f"{a.stat().st_size:>7}", name)
record = "\n".join(lines) + "\n"
Path("manifest.txt").write_bytes(record.encode())
print("Manifest hash:",
      hashlib.sha256(record.encode()).hexdigest()[:24])

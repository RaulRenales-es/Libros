import hashlib
from common import *

record = {x["file"]: x for x in read_csv("custody.csv")}
lines = []
for a in sorted(x for x in EV.rglob("*") if x.is_file()):
    n = a.relative_to(EV).as_posix()
    h = hashlib.sha256(a.read_bytes()).hexdigest()
    lines.append(f"{h}  {n}")
    note = ""
    if n not in record and n != "custody.csv":
        note = "  <- not in the record"
    elif n in record and int(record[n]["bytes"]) != a.stat().st_size:
        note = "  <- different size"
    print(h[:10], n if len(n) < 46 else n[:38] + "…" + n[-6:], note)
seal = "\n".join(lines) + "\n"
Path("manifest.txt").write_bytes(seal.encode())
print("Manifest hash:",
      hashlib.sha256(seal.encode()).hexdigest()[:24])

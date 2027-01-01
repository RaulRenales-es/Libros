# Inventory and sealing
from common import BASE, sha

rows = []
for p in sorted(BASE.rglob("*")):
    if p.is_file():
        b = p.read_bytes()
        r = p.relative_to(BASE).as_posix()
        rows.append(f"{sha(b)}  {r}")
        print(f"{r:<22}{len(b):>7}  {sha(b)[:16]}")
man = "\n".join(rows) + "\n"
open("manifest.txt", "w", encoding="utf-8",
     newline="\n").write(man)
print("Manifest:", sha(man))

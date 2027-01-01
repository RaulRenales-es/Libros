# Inventario y sellado
from comun import BASE, sha

filas = []
for p in sorted(BASE.rglob("*")):
    if p.is_file():
        b = p.read_bytes()
        r = p.relative_to(BASE).as_posix()
        filas.append(f"{sha(b)}  {r}")
        print(f"{r:<22}{len(b):>7}  {sha(b)[:16]}")
man = "\n".join(filas) + "\n"
open("manifiesto.txt", "w", encoding="utf-8",
     newline="\n").write(man)
print("Manifiesto:", sha(man))

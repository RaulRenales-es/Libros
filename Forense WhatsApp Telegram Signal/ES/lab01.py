import hashlib
from comun import *

acta = {x["archivo"]: x for x in lee_csv("custodia.csv")}
lineas = []
for a in sorted(x for x in EV.rglob("*") if x.is_file()):
    n = a.relative_to(EV).as_posix()
    h = hashlib.sha256(a.read_bytes()).hexdigest()
    lineas.append(f"{h}  {n}")
    nota = ""
    if n not in acta and n != "custodia.csv":
        nota = "  <- no figura en el acta"
    elif n in acta and int(acta[n]["bytes"]) != a.stat().st_size:
        nota = "  <- tamaño distinto"
    print(h[:10], n if len(n) < 46 else n[:38] + "…" + n[-6:], nota)
sello = "\n".join(lineas) + "\n"
Path("manifiesto.txt").write_bytes(sello.encode())
print("Hash del manifiesto:",
      hashlib.sha256(sello.encode()).hexdigest()[:24])

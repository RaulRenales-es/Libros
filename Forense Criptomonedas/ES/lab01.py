import hashlib
from comun import *

lineas = []
for a in sorted(x for x in EV.rglob("*") if x.is_file()):
    h = hashlib.sha256(a.read_bytes()).hexdigest()
    nombre = a.relative_to(EV).as_posix()
    lineas.append(f"{h}  {nombre}")
    print(h[:12], f"{a.stat().st_size:>7}", nombre)
acta = "\n".join(lineas) + "\n"
Path("manifiesto.txt").write_bytes(acta.encode())
print("Hash del manifiesto:",
      hashlib.sha256(acta.encode()).hexdigest()[:24])

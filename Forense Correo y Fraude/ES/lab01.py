import hashlib
from comun import *

relacion = ""
for p in sorted(x for x in EV.rglob("*") if x.is_file()):
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    nombre = p.relative_to(EV).as_posix()
    relacion += f"{h}  {nombre}\n"
    print(h[:16] + "…", f"{p.stat().st_size:>6}", nombre)
print("hash de la lista:")
print(hashlib.sha256(relacion.encode()).hexdigest())

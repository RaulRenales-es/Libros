import hashlib
from comun import *

c = captura()
for a in sorted(EV.rglob("*")):
    if a.is_file() and "disco" not in a.parts:
        h = hashlib.sha256(a.read_bytes()).hexdigest()
        print(f"{h[:16]}…  {a.name}")
print("Bytes declarados:", c["bytes"])
m = Memoria()
print("Bytes en archivo:", len(m.raw))
fin = 0
for ini, sig in c["rangos"]:
    if ini > fin:
        vacio = not any(m.raw[fin:ini])
        print("Hueco", f"{fin:#x}-{ini:#x}",
              "todo ceros:", vacio)
    fin = sig
ceros = sum(not any(m.raw[i:i + PAG]) for i in range(0, fin, PAG))
print("Páginas a cero:", ceros, "/", fin // PAG)
print("Arranque (UTC):", hora(m.arranque))
print(f"{c['segundos']} s, {fin / 2**20 / c['segundos']:.2f} MiB/s")

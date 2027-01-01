import base64
import re
from comun import *

m = Memoria()
for va in m.busca(b"CMva"):
    clave, nombre, valor = m.texto(va).split("|", 2)
    print(f"{clave}|{nombre}")
    capa, n = valor, 0
    while True:
        print(f"  [{n}] {capa[:58]!r}{'…' if len(capa) > 58 else ''}")
        b = re.search(r"[A-Za-z0-9+/]{40,}={0,2}", capa)
        if not b:
            break
        d = base64.b64decode(b[0])
        capa = d.decode("utf-16-le" if d[1] == 0 else "utf-8")
        n += 1
    if n:
        print(capa)

from collections import defaultdict
from comun import *

HABITUAL = {"203.0.113.20": "oficina",
            "203.0.113.201": "móvil"}
clave = iso("2026-11-10T07:34:50Z")
ses = defaultdict(list)
for a in lee_csv("accesos.csv"):
    ses[a["sesion"]].append(a)
for s, acc in sorted(ses.items()):
    print(s, acc[0]["agente"], "·",
          "empieza con", acc[0]["metodo"])
    for ip in dict.fromkeys(a["ip"] for a in acc):
        f = [iso(a["hora"]) for a in acc if a["ip"] == ip]
        print(f"    {ip:<15} {HABITUAL.get(ip, '???'):<8}",
              hora(f[0]), "→", hora(f[-1]), f"({len(f)})")
    tras = sum(iso(a["hora"]) > clave for a in acc)
    if iso(acc[0]["hora"]) < clave and tras:
        print("    ", "usos tras cambiar la contraseña:", tras)

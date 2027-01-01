from comun import *

m, c = Memoria(), captura()
ini = datetime.fromisoformat(c["inicio"].replace("Z", "+00:00"))
por_pagina = c["segundos"] / (c["bytes"] / PAG)
cuando = lambda f: f // PAG * por_pagina
fis = lambda va: m.pte(va)[1]
for p in m.procesos():
    if p["pid"] not in (2904, 3120, 4012):
        continue
    t = [cuando(fis(p["va"])), cuando(p["dtb"])] if p["dtb"] else []
    for z in m.zonas(p):
        for v in range(z["ini"], z["fin"], PAG):
            f = m.pte(v, p["dtb"])[1]
            if f is not None:
                t.append(cuando(f))
    print(p["pid"], p["nombre"], "objeto", f"{t[0]:.1f} s;",
          "ventana", f"{min(t):.1f}-{max(t):.1f} s")
nav = next(p for p in m.procesos() if p["pid"] == 2904)
roto = m.q(nav["va"] + 40) - 40
for n, va in (("origen del enlace", nav["va"]),
              ("destino del enlace", roto)):
    s = cuando(fis(va))
    print(f"{n:19} {fis(va):#09x}",
          f"{ini + timedelta(seconds=s):%H:%M:%S}",
          m.lee(va - 16, 4))

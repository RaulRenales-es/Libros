from comun import *

m = Memoria()
TERMINO = "BN-7731"


def todas(datos, x):
    i = datos.find(x)
    while i >= 0:
        yield i
        i = datos.find(x, i + 1)


propietario = {}
for p in m.procesos():
    if p["dtb"]:
        for z in m.zonas(p):
            for va in range(z["ini"], z["fin"], PAG):
                _, f = m.pte(va, p["dtb"])
                if f is not None:
                    propietario.setdefault(f // PAG, f"{p['pid']} {va:#x}")

print("Búsqueda física")
for cod in ("ascii", "utf-16-le"):
    for i in todas(m.raw, TERMINO.encode(cod)):
        ini = max(i - 28, 0)
        ctx = m.raw[ini:i + 12].decode("latin-1")
        ctx = "".join(c if c.isprintable() else "." for c in ctx)
        print(f"  {i:#09x} {cod:6} {ctx}", 
              propietario.get(i // PAG, "sin dueño"))

print("Búsqueda por proceso")
for p in m.procesos():
    for z in (m.zonas(p) if p["dtb"] else []):
        d = m.lee(z["ini"], z["fin"] - z["ini"], p["dtb"])
        for i in todas(d, TERMINO.encode()):
            va = z["ini"] + i
            print(f"  {p['pid']} {p['nombre']} {va:#x}",
                  "cruza página"
                  if va // PAG != (va + 6) // PAG else "")

from comun import *

m = Memoria()
por = {p["va"]: p for p in m.procesos()}
for h in sorted(m.hilos(), key=lambda h: h["crea"]):
    p = por.get(h["prop"])
    if not p or not p["dtb"]:
        continue
    lista = [n for a, t, n in m.modulos(p) if a <= h["inicio"] < a + t]
    z = [z for z in m.zonas(p) if z["ini"] <= h["inicio"] < z["fin"]]
    if lista:
        continue
    desde = (h["crea"] - p["crea"]) / 10**7
    print(f"{p['pid']} {p['nombre']} tid {h['tid']} {h['inicio']:#x}")
    print("  creado", hms(h["crea"]),
          f"(+{desde:.0f} s)", "fuera de todo módulo;",
          "zona privada" if z and not z[0]["tipo"] else "?")

from comun import *

m = Memoria()
for p in m.procesos():
    if not p["dtb"]:
        continue
    for z in m.zonas(p):
        paginas = range(z["ini"], z["fin"], PAG)
        reales = {permisos(m.pte(v, p["dtb"])[0]) for v in paginas
                  if m.pte(v, p["dtb"])[1] is not None}
        ejec = any("X" in r for r in reales) or z["prot"] & 4
        if z["tipo"] or not ejec:
            continue
        d = m.lee(z["ini"], 16, p["dtb"])
        print(f"{p['pid']} {p['nombre']} {z['ini']:#x}-{z['fin']:#x}")
        print("  descriptor", PROT[z["prot"]],
              "| páginas", sorted(reales))
        print("  ", d.hex(" "))
        hs = [h["tid"] for h in m.hilos() if h["prop"] == p["va"]
              and z["ini"] <= h["inicio"] < z["fin"]]
        print("  hilos que empiezan dentro:", hs)

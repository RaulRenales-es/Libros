from comun import *

m = Memoria()
ps = m.procesos()
por = {p["pid"]: p for p in ps}
PADRE = {"svchost.exe": "servicios.exe", "servicios.exe": "gestorses.exe"}


def pinta(pid, nivel):
    for p in (x for x in ps if x["ppid"] == pid and x["pid"] != pid):
        fin = " (terminado)" if p["fin"] else ""
        print(f"{'  ' * nivel}{p['pid']} {p['nombre']}",
              hms(p["crea"]) + fin)
        pinta(p["pid"], nivel + 1)


pinta(0, 0)
print()
for p in ps:
    padre = por.get(p["ppid"], {}).get("nombre")
    if PADRE.get(p["nombre"], padre) != padre:
        print(p["pid"], "padre inesperado:", padre)
    if not p["dtb"]:
        continue
    img = m.q(p["peb"], 1, p["dtb"])
    z = next(z for z in m.zonas(p) if z["ini"] == img)
    dice = m.modulos(p)[0][2]
    real, borrado = m.fichero(z["fich"])
    if dice != real or borrado:
        print(p["pid"], "dice ser:  ", dice)
        print(p["pid"], "procede de:", real,
              "(pendiente de borrado)" if borrado else "")
    if p["nombre"] in ("winword.exe", "svchost.exe"):
        print(p["pid"], m.orden(p))

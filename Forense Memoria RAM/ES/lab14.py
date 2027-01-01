import csv
from comun import *

m = Memoria()
por = {p["va"]: p for p in m.procesos()}
filas = list(csv.DictReader((EV / "proxy.csv").open(encoding="utf-8"),
                            delimiter=";"))


def seg(s):
    h, mi, se = map(int, s.split(":"))
    return h * 3600 + mi * 60 + se



for c in sorted(m.conexiones(), key=lambda c: c["crea"]):
    p = por[c["prop"]]
    print(f"{hms(c['crea'])} {p['pid']} {p['nombre']:14} {c['local']} "
          f"-> {c['remoto']}", "cerrada" if c["fin"] else "")
    ip, pto = c["remoto"].split(":")
    for f in filas:
        if (f["destino"], f["puerto"]) == (ip, pto):
            dif = seg(f["hora_utc"]) - seg(hms(c["crea"]))
            print(f"    proxy {f['hora_utc']} ({dif:+} s)",
                  "subidos", f["subidos"], "bajados",
                  f["bajados"])
p = next(x for x in por.values() if x["pid"] == 4012)
for z in m.zonas(p):
    d = m.lee(z["ini"], z["fin"] - z["ini"], p["dtb"])
    i = d.find(b"COLA r4")
    if i >= 0:
        filas = d[i:d.index(b"\0", i)].decode().split("\n")[1:]
        print(*filas, sep="\n")
        env = [f for f in filas if f.startswith("enviado")]
        print("suma de «enviado»:",
              sum(int(f.split("|")[2]) for f in env))

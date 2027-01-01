import csv
from comun import *

m, c = Memoria(), captura()
por = {p["va"]: p for p in m.procesos()}
ev = []
for p in por.values():
    if p["pid"] in (2216, 3120, 3388, 4012):
        t = f"{p['pid']} {p['nombre']}"
        ev.append((p["crea"], "Proc", "empieza " + t))
        if p["fin"]:
            ev.append((p["fin"], "Proc", "termina " + t))
for h in m.hilos():
    if h["inicio"] < 0x7FF000000000:
        t = "hilo en zona privada de"
        ev.append((h["crea"], "Thrd", f"{t} {por[h['prop']]['pid']}"))
for x in m.conexiones():
    pid = por[x["prop"]]["pid"]
    if pid in (3388, 4012):
        ev.append((x["crea"], "TcpE", f"{pid} -> {x['remoto']}"))
correc = timedelta(seconds=-c["reloj_desfase_s"])
v = [(hora(t) + correc, o, x) for t, o, x in ev]
proxy = (EV / "proxy.csv").open(encoding="utf-8")
for f in csv.DictReader(proxy, delimiter=";"):
    if f["destino"] != "192.0.2.80":
        t = "2026-12-03T" + f["hora_utc"] + "+00:00"
        v.append((datetime.fromisoformat(t), "proxy",
                  f"{f['destino']} {'subidos'} {f['subidos']} "
                  f"{'bajados'} {f['bajados']}"))
for t, o, x in sorted(v):
    print(f"{t:%H:%M:%S} {o:5} {x}")

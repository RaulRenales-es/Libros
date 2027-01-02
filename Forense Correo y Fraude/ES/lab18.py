from comun import *
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

try:
    MAD = ZoneInfo("Europe/Madrid")
except ZoneInfoNotFoundError:
    raise SystemExit("Instala la base horaria: pip install tzdata")
H, B = "hora", "banco"
linea = [(entrada(m)[2], "correo", n + " " + str(m["Subject"]))
         for n, m in correos()]


def pon(fuente, filas):
    linea.extend((iso(t), fuente, x) for t, x in filas)


pon("dominio", (
    (r["events"][0]["eventDate"], "alta de "
     + r["ldhName"]) for r in lee_json("dominios.json")
    if r["events"][0]["eventDate"] > "2026-10-01"))
pon("acceso", (
    (a[H], a["sesion"] + " " + a["ip"])
    for a in lee_csv("accesos.csv")
    if a["sesion"] == "S-58"))
pon("buzón", (
    (r[H], r["sesion"] + " " + r["accion"])
    for r in lee_jsonl("auditoria.jsonl")))
pon("llamada", (
    (a[H], a["destino"] + f" ({a['segundos']} s)")
    for a in lee_csv("llamadas.csv")))
pon("pago", (
    (m[H], f"{m['origen']} → {m['destino']} "
     + euros(centimos(m["importe"])))
    for m in lee_csv(B, "movimientos.csv")))
pon("aviso",
    ((t, k) for k, t in lee_json(B, "avisos.json").items()))
for t, f, x in sorted(linea):
    print(t.astimezone(MAD).strftime("%d-%m %H:%M:%S"), f"{f:<8}", x)

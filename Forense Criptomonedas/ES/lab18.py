from zoneinfo import ZoneInfo
from claves import eip55
from comun import *

F = []


def pon(t, fuente, que):
    F.append((iso(t) if isinstance(t, str)
              else datetime.fromtimestamp(t, UTC), fuente, que))


H = "hora"
pon("2026-10-06T11:40+02:00", "orden",
    "Bruno Leiva entra en el despacho")
c = lee_json("equipo", "telares.wallet")
pon(c["creado"], "BL-07",
    "se crea la cartera de vigilancia")
for h in lee_csv("equipo", "historial.csv"):
    pon(h[H], "BL-07", h["url"].split("//")[1][:34])
for a in lee_csv("cambrea", "accesos.csv"):
    if a["cuenta"] == "88213":
        pon(a[H], "Cambrea", "acceso 88213 desde " + a["ip"])
NOM = nombres()
for x in txs_btc():
    if x["vin"]:
        s = next((s for s in x["vout"] if dir_sal(s) in NOM), x["vout"][0])
        pon(x["status"]["block_time"], "Bitcoin",
            "mezcla de cinco" if len(x["vin"]) > 3
            else btc(s["value"]) + " → "
            + NOM.get(dir_sal(s), corta(dir_sal(s), 4)))
for r in lee_json("eth", "recibos.json"):
    for g in r["logs"][:1]:
        v = int(g["data"], 16) // 10**6
        if len(g["topics"]) == 3 and 0 < v < 10**9:
            pon(int(r["blockTimestamp"], 16), "Ethereum", f"{v} USDT → "
                + corta(eip55(bytes.fromhex(g["topics"][2][-40:])), 4))
try:
    MADRID = ZoneInfo("Europe/Madrid")
except Exception:
    raise SystemExit("pip install tzdata")
for t, fuente, que in sorted(F):
    if t >= iso("2026-10-06T00:00Z"):
        print(t.astimezone(MADRID).strftime("%d-%m %H:%M"),
              f"{fuente:<9}", que)

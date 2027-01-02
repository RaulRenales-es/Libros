from zoneinfo import ZoneInfo
from keys import eip55
from common import *

F = []


def put(t, source, what):
    F.append((iso(t) if isinstance(t, str)
              else datetime.fromtimestamp(t, UTC), source, what))


H = "time"
put("2026-10-06T11:40+02:00", "order",
    "Bruno Leiva enters the office")
c = read_json("laptop", "telares.wallet")
put(c["created"], "BL-07",
    "watch-only wallet created")
for h in read_csv("laptop", "history.csv"):
    put(h[H], "BL-07", h["url"].split("//")[1][:34])
for a in read_csv("cambrea", "logins.csv"):
    if a["account"] == "88213":
        put(a[H], "Cambrea", "88213 login from " + a["ip"])
NOM = names()
for x in btc_txs():
    if x["vin"]:
        s = next((s for s in x["vout"] if out_addr(s) in NOM), x["vout"][0])
        put(x["status"]["block_time"], "Bitcoin",
            "mix of five" if len(x["vin"]) > 3
            else btc(s["value"]) + " → "
            + NOM.get(out_addr(s), short(out_addr(s), 4)))
for r in read_json("eth", "receipts.json"):
    for g in r["logs"][:1]:
        v = int(g["data"], 16) // 10**6
        if len(g["topics"]) == 3 and 0 < v < 10**9:
            put(int(r["blockTimestamp"], 16), "Ethereum", f"{v} USDT → "
                + short(eip55(bytes.fromhex(g["topics"][2][-40:])), 4))
try:
    MADRID = ZoneInfo("Europe/Madrid")
except Exception:
    raise SystemExit("pip install tzdata")
for t, source, what in sorted(F):
    if t >= iso("2026-10-06T00:00Z"):
        print(t.astimezone(MADRID).strftime("%d-%m %H:%M"),
              f"{source:<9}", what)

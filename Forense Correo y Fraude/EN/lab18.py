from common import *
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

try:
    MAD = ZoneInfo("Europe/Madrid")
except ZoneInfoNotFoundError:
    raise SystemExit("Install the time zone data: pip install tzdata")
H, B = "time", "bank"
line = [(entry(m)[2], "mail", n + " " + str(m["Subject"]))
         for n, m in mails()]


def put(source, rows):
    line.extend((iso(t), source, x) for t, x in rows)


put("domain", (
    (r["events"][0]["eventDate"], "registration of "
     + r["ldhName"]) for r in read_json("domains.json")
    if r["events"][0]["eventDate"] > "2026-10-01"))
put("sign-in", (
    (a[H], a["session"] + " " + a["ip"])
    for a in read_csv("signins.csv")
    if a["session"] == "S-58"))
put("mailbox", (
    (r[H], r["session"] + " " + r["action"])
    for r in read_jsonl("audit.jsonl")))
put("call", (
    (a[H], a["to"] + f" ({a['seconds']} s)")
    for a in read_csv("calls.csv")))
put("payment", (
    (m[H], f"{m['from']} → {m['to']} "
     + euros(cents(m["amount"])))
    for m in read_csv(B, "movements.csv")))
put("notice",
    ((t, k) for k, t in read_json(B, "notices.json").items()))
for t, f, x in sorted(line):
    print(t.astimezone(MAD).strftime("%d-%m %H:%M:%S"), f"{f:<8}", x)

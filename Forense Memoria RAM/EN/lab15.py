import csv
from common import *

m, c = Memory(), capture()
by = {p["va"]: p for p in m.processes()}
ev = []
for p in by.values():
    if p["pid"] in (2216, 3120, 3388, 4012):
        t = f"{p['pid']} {p['name']}"
        ev.append((p["create"], "Proc", "starts " + t))
        if p["end"]:
            ev.append((p["end"], "Proc", "ends " + t))
for h in m.threads():
    if h["begin"] < 0x7FF000000000:
        t = "thread in private region of"
        ev.append((h["create"], "Thrd", f"{t} {by[h['owner']]['pid']}"))
for x in m.connections():
    pid = by[x["owner"]]["pid"]
    if pid in (3388, 4012):
        ev.append((x["create"], "TcpE", f"{pid} -> {x['remoto']}"))
shift = timedelta(seconds=-c["clock_offset_s"])
v = [(to_utc(t) + shift, o, x) for t, o, x in ev]
proxy = (EV / "proxy.csv").open(encoding="utf-8")
for f in csv.DictReader(proxy, delimiter=";"):
    if f["dest"] != "192.0.2.80":
        t = "2026-12-03T" + f["time_utc"] + "+00:00"
        v.append((datetime.fromisoformat(t), "proxy",
                  f"{f['dest']} {'up'} {f['up']} "
                  f"{'down'} {f['down']}"))
for t, o, x in sorted(v):
    print(f"{t:%H:%M:%S} {o:5} {x}")

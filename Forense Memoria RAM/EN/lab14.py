import csv
from common import *

m = Memory()
by = {p["va"]: p for p in m.processes()}
rows = list(csv.DictReader((EV / "proxy.csv").open(encoding="utf-8"),
                            delimiter=";"))


def seg(s):
    h, mi, se = map(int, s.split(":"))
    return h * 3600 + mi * 60 + se



for c in sorted(m.connections(), key=lambda c: c["create"]):
    p = by[c["owner"]]
    print(f"{hms(c['create'])} {p['pid']} {p['name']:14} {c['local']} "
          f"-> {c['remoto']}", "closed" if c["end"] else "")
    ip, pto = c["remoto"].split(":")
    for f in rows:
        if (f["dest"], f["port"]) == (ip, pto):
            dif = seg(f["time_utc"]) - seg(hms(c["create"]))
            print(f"    proxy {f['time_utc']} ({dif:+} s)",
                  "up", f["up"], "down",
                  f["down"])
p = next(x for x in by.values() if x["pid"] == 4012)
for z in m.regions(p):
    d = m.read(z["start"], z["end"] - z["start"], p["dtb"])
    i = d.find(b"QUEUE r4")
    if i >= 0:
        rows = d[i:d.index(b"\0", i)].decode().split("\n")[1:]
        print(*rows, sep="\n")
        done = [f for f in rows if f.startswith("sent")]
        print("sum of sent items:",
              sum(int(f.split("|")[2]) for f in done))

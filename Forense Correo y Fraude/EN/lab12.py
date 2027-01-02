from collections import defaultdict
from common import *

USUAL = {"203.0.113.20": "office",
            "203.0.113.201": "mobile"}
key = iso("2026-11-10T07:34:50Z")
ses = defaultdict(list)
for a in read_csv("signins.csv"):
    ses[a["session"]].append(a)
for s, acc in sorted(ses.items()):
    print(s, acc[0]["agent"], "·",
          "starts with", acc[0]["method"])
    for ip in dict.fromkeys(a["ip"] for a in acc):
        f = [iso(a["time"]) for a in acc if a["ip"] == ip]
        print(f"    {ip:<15} {USUAL.get(ip, '???'):<8}",
              stamp(f[0]), "→", stamp(f[-1]), f"({len(f)})")
    after = sum(iso(a["time"]) > key for a in acc)
    if iso(acc[0]["time"]) < key and after:
        print("    ", "uses after the password change:", after)

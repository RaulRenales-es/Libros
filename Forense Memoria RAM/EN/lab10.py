from common import *

m = Memory()
by = {p["va"]: p for p in m.processes()}
for h in sorted(m.threads(), key=lambda h: h["create"]):
    p = by.get(h["owner"])
    if not p or not p["dtb"]:
        continue
    plist = [n for a, t, n in m.modules(p) if a <= h["begin"] < a + t]
    z = [z for z in m.regions(p) if z["start"] <= h["begin"] < z["end"]]
    if plist:
        continue
    desde = (h["create"] - p["create"]) / 10**7
    print(f"{p['pid']} {p['name']} tid {h['tid']} {h['begin']:#x}")
    print("  created", hms(h["create"]),
          f"(+{desde:.0f} s)", "outside every module;",
          "private region" if z and not z[0]["kind"] else "?")

from common import *

m = Memory()
for p in m.processes():
    if not p["dtb"]:
        continue
    for z in m.regions(p):
        pages = range(z["start"], z["end"], PAG)
        actuals = {perms(m.pte(v, p["dtb"])[0]) for v in pages
                  if m.pte(v, p["dtb"])[1] is not None}
        execu = any("X" in r for r in actuals) or z["prot"] & 4
        if z["kind"] or not execu:
            continue
        d = m.read(z["start"], 16, p["dtb"])
        print(f"{p['pid']} {p['name']} {z['start']:#x}-{z['end']:#x}")
        print("  descriptor", PROT[z["prot"]],
              "| pages", sorted(actuals))
        print("  ", d.hex(" "))
        hs = [h["tid"] for h in m.threads() if h["owner"] == p["va"]
              and z["start"] <= h["begin"] < z["end"]]
        print("  threads starting inside:", hs)

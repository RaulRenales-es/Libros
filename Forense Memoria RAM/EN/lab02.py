from common import *

m, c = Memory(), capture()
start = datetime.fromisoformat(c["begin"].replace("Z", "+00:00"))
per_page = c["seconds"] / (c["bytes"] / PAG)
at = lambda f: f // PAG * per_page
fis = lambda va: m.pte(va)[1]
for p in m.processes():
    if p["pid"] not in (2904, 3120, 4012):
        continue
    t = [at(fis(p["va"])), at(p["dtb"])] if p["dtb"] else []
    for z in m.regions(p):
        for v in range(z["start"], z["end"], PAG):
            f = m.pte(v, p["dtb"])[1]
            if f is not None:
                t.append(at(f))
    print(p["pid"], p["name"], "object", f"{t[0]:.1f} s;",
          "window", f"{min(t):.1f}-{max(t):.1f} s")
nav = next(p for p in m.processes() if p["pid"] == 2904)
broken = m.q(nav["va"] + 40) - 40
for n, va in (("link source", nav["va"]),
              ("link target", broken)):
    s = at(fis(va))
    print(f"{n:19} {fis(va):#09x}",
          f"{start + timedelta(seconds=s):%H:%M:%S}",
          m.read(va - 16, 4))

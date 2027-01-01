from common import *

m = Memory()
TERM = "BN-7731"


def find_all(data, x):
    i = data.find(x)
    while i >= 0:
        yield i
        i = data.find(x, i + 1)


owner_of = {}
for p in m.processes():
    if p["dtb"]:
        for z in m.regions(p):
            for va in range(z["start"], z["end"], PAG):
                _, f = m.pte(va, p["dtb"])
                if f is not None:
                    owner_of.setdefault(f // PAG, f"{p['pid']} {va:#x}")

print("Physical search")
for enc in ("ascii", "utf-16-le"):
    for i in find_all(m.raw, TERM.encode(enc)):
        start = max(i - 28, 0)
        ctx = m.raw[start:i + 12].decode("latin-1")
        ctx = "".join(c if c.isprintable() else "." for c in ctx)
        print(f"  {i:#09x} {enc:6} {ctx}", 
              owner_of.get(i // PAG, "no owner"))

print("Per-process search")
for p in m.processes():
    for z in (m.regions(p) if p["dtb"] else []):
        d = m.read(z["start"], z["end"] - z["start"], p["dtb"])
        for i in find_all(d, TERM.encode()):
            va = z["start"] + i
            print(f"  {p['pid']} {p['name']} {va:#x}",
                  "crosses page"
                  if va // PAG != (va + 6) // PAG else "")

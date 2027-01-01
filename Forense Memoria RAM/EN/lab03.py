from common import *

m = Memory()
p = next(x for x in m.processes() if x["pid"] == 2216)


def walk(va, dtb):
    print(f"{va:#x}")
    t = dtb
    for name, n in (("PML4", 39), ("PDPT", 30), ("PD", 21), ("PT", 12)):
        i = (va >> n) & 511
        pos = (t & 0xFFFFFFFFFF000) + i * 8
        e = struct.unpack_from("<Q", m.raw, pos)[0]
        print(f"  {name:4} [{i:3}] = {e:#018x}")
        t = e
        if not e & P or (n == 21 and e & 0x80):
            break
    e, f = m.pte(va, dtb)
    if f is None:
        print("  not present; in pagefile:",
              hex((e >> 12) * PAG + va % PAG))
    else:
        print("  physical", hex(f), perms(e))


walk(0x7FF800001A00, p["dtb"])
walk(0x1F0003010, p["dtb"])
walk(p["va"], p["dtb"])

from comun import *

m = Memoria()
p = next(x for x in m.procesos() if x["pid"] == 2216)


def recorre(va, dtb):
    print(f"{va:#x}")
    t = dtb
    for nombre, n in (("PML4", 39), ("PDPT", 30), ("PD", 21), ("PT", 12)):
        i = (va >> n) & 511
        pos = (t & 0xFFFFFFFFFF000) + i * 8
        e = struct.unpack_from("<Q", m.raw, pos)[0]
        print(f"  {nombre:4} [{i:3}] = {e:#018x}")
        t = e
        if not e & P or (n == 21 and e & 0x80):
            break
    e, f = m.pte(va, dtb)
    if f is None:
        print("  no presente; en pagefile:",
              hex((e >> 12) * PAG + va % PAG))
    else:
        print("  física", hex(f), permisos(e))


recorre(0x7FF800001A00, p["dtb"])
recorre(0x1F0003010, p["dtb"])
recorre(p["va"], p["dtb"])

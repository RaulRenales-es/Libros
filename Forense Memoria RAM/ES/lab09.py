from comun import *

m = Memoria()
SYS = 0x7FF800000000
disco = (EV / "disco" / "sysapi.dll").read_bytes()
marcos = {}
for p in m.procesos():
    if p["dtb"]:
        _, f = m.pte(SYS + PAG, p["dtb"])
        marcos.setdefault(f // PAG, []).append(p)
for marco, ps in sorted(marcos.items(), key=lambda x: -len(x[1])):
    print("marco", hex(marco), len(ps), "procesos",
          "" if len(ps) > 1 else f"{ps[0]['pid']} {ps[0]['nombre']}")
    vivo = m.lee(SYS + PAG, PAG, ps[0]["dtb"])
    i = 0
    while i < PAG:
        if vivo[i] == disco[PAG + i]:
            i += 1
            continue
        b = vivo[i:i + 5]
        txt = b[:3].hex(" ")
        if b[0] == 0xE9:
            d = SYS + PAG + i + 5 + struct.unpack("<i", b[1:])[0]
            mod = [n for a, t, n in m.modulos(ps[0]) if a <= d < a + t]
            txt = f"jmp {d:#x} {mod[0] if mod else '?'}"
        print(f"   +{PAG + i:#x} {txt}")
        i += 5

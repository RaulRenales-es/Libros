from common import *

m = Memory()
SYS = 0x7FF800000000
disk = (EV / "disk" / "sysapi.dll").read_bytes()
frames = {}
for p in m.processes():
    if p["dtb"]:
        _, f = m.pte(SYS + PAG, p["dtb"])
        frames.setdefault(f // PAG, []).append(p)
for frame, ps in sorted(frames.items(), key=lambda x: -len(x[1])):
    print("frame", hex(frame), len(ps), "processes",
          "" if len(ps) > 1 else f"{ps[0]['pid']} {ps[0]['name']}")
    live = m.read(SYS + PAG, PAG, ps[0]["dtb"])
    i = 0
    while i < PAG:
        if live[i] == disk[PAG + i]:
            i += 1
            continue
        b = live[i:i + 5]
        txt = b[:3].hex(" ")
        if b[0] == 0xE9:
            d = SYS + PAG + i + 5 + struct.unpack("<i", b[1:])[0]
            mod = [n for a, t, n in m.modules(ps[0]) if a <= d < a + t]
            txt = f"jmp {d:#x} {mod[0] if mod else '?'}"
        print(f"   +{PAG + i:#x} {txt}")
        i += 5

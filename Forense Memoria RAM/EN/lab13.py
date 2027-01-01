from common import *

m = Memory()
plist = m.all_drivers()
every = m.all_drivers(hidden=True)
print("On the list:", [n for _, _, n, _ in plist])
for base, size, n, a in every:
    if a not in {x[3] for x in plist}:
        print("Sweep only:", n, hex(base), size, "bytes",
              m.read(base, 2))
i = 0
while (d := m.q(m.callbacks + 8 * i)):
    for name, v in (("list", plist), ("sweep", every)):
        mod = [n for b, t, n, _ in v if b <= d < b + t]
        print("callback", i, hex(d), name,
              mod[0] if mod else "NO MODULE")
    i += 1

from common import *

m = Memory()
plist = set()
for step in (0, 8):                           # union of both directions
    va = m.q(m.plist + step)
    while va != m.plist and m.process(va - 40):
        plist.add(va - 40)
        va = m.q(va + step)
table = set()
va = m.pids
while m.q(va):
    table.add(m.q(va + 8))
    va += 16
threads = {h["owner"] for h in m.threads() if not h["end"]}
net = {c["owner"] for c in m.connections()}
print("  pid name            list  table thrds net  end")
for p in m.processes():
    v = p["va"]
    s = ["x" if v in c else "." for c in (plist, table, threads, net)]
    print(f"{p['pid']:5} {p['name']:15} {s[0]:5} {s[1]:5} {s[2]:5} "
          f"{s[3]:4} {hms(p['end'])}")

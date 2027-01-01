from common import *

m = Memory()


def walk(step):
    va, out, limit = m.q(m.plist + step), [], 0
    while va != m.plist and limit < 200:
        p = m.process(va - 40)
        if not p:
            print("  broken link to", hex(va - 40))
            break
        out.append(p)
        va, limit = m.q(va + step), limit + 1
    return out


print("Forwards")
a = walk(0)
for p in a:
    print(f"  {p['pid']:5} {p['ppid']:5} {hms(p['create'])} {p['name']}")
print("Backwards")
b = walk(8)
va_a = {p["pid"] for p in a}
print("  backwards only:",
      [f"{p['pid']} {p['name']}" for p in b if p["pid"] not in va_a])

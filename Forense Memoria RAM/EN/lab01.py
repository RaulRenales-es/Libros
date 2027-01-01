import hashlib
from common import *

c = capture()
for a in sorted(EV.rglob("*")):
    if a.is_file() and "disk" not in a.parts:
        h = hashlib.sha256(a.read_bytes()).hexdigest()
        print(f"{h[:16]}…  {a.name}")
print("Bytes declared:", c["bytes"])
m = Memory()
print("Bytes in file:   ", len(m.raw))
end = 0
for start, nxt in c["ranges"]:
    if start > end:
        blank = not any(m.raw[end:start])
        print("Gap", f"{end:#x}-{start:#x}",
              "all zeros:", blank)
    end = nxt
zeros = sum(not any(m.raw[i:i + PAG]) for i in range(0, end, PAG))
print("Zero pages:", zeros, "/", end // PAG)
print("Boot (UTC):", to_utc(m.boot))
print(f"{c['seconds']} s, {end / 2**20 / c['seconds']:.2f} MiB/s")

import base64
import re
from common import *

m = Memory()
for va in m.sweep(b"CMva"):
    key, name, value = m.text(va).split("|", 2)
    print(f"{key}|{name}")
    layer, n = value, 0
    while True:
        print(f"  [{n}] {layer[:58]!r}{'…' if len(layer) > 58 else ''}")
        b = re.search(r"[A-Za-z0-9+/]{40,}={0,2}", layer)
        if not b:
            break
        d = base64.b64decode(b[0])
        layer = d.decode("utf-16-le" if d[1] == 0 else "utf-8")
        n += 1
    if n:
        print(layer)

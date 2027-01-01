# Memoria: filas vivas y restos de filas borradas
import re, sqlite3
from comun import BASE

db = BASE / "memory.sqlite"
uri = f"file:{db.as_posix()}?mode=ro&immutable=1"
k = sqlite3.connect(uri, uri=True)
vivas = list(k.execute("SELECT * FROM memory"))
k.close()
for f in vivas:
    print("VIVA  ", f[0], "|", f[3], "|", f[4])
crudo = db.read_bytes().decode("utf-8", "replace")
tramos = re.findall(r"[^\x00-\x1f\ufffd]{12,}", crudo)
ids = {f[0] for f in vivas}
for x in tramos:
    for m in re.finditer(r"MEM-\d{4}", x):
        if m.group() not in ids:
            print("BORRADA", x[m.start():][:200])

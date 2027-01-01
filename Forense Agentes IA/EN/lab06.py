# Memory: live rows and remnants of deleted rows
import re, sqlite3
from common import BASE

db = BASE / "memory.sqlite"
uri = f"file:{db.as_posix()}?mode=ro&immutable=1"
k = sqlite3.connect(uri, uri=True)
live = list(k.execute("SELECT * FROM memory"))
k.close()
for f in live:
    print("LIVE   ", f[0], "|", f[3], "|", f[4])
raw = db.read_bytes().decode("utf-8", "replace")
runs = re.findall(r"[^\x00-\x1f\ufffd]{12,}", raw)
ids = {f[0] for f in live}
for x in runs:
    for m in re.finditer(r"MEM-\d{4}", x):
        if m.group() not in ids:
            print("DELETED", x[m.start():][:200])

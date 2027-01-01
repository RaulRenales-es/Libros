# Coverage: what each source contains and lacks
import json
from common import BASE

for p in sorted(BASE.glob("*.jsonl")):
    ok = bad = 0
    times, fields = [], set()
    for line in p.read_text("utf-8").splitlines():
        try:
            x = json.loads(line)
        except json.JSONDecodeError:
            bad += 1
            continue
        ok += 1
        fields |= set(x)
        h = (x.get("ts") or x.get("start")
             or x.get("shown_at"))
        if h:
            times.append(h)
    print(p.name, "|", ok, "valid,", bad, "broken")
    print("  ", min(times)[:19], "->", max(times)[:19])
    print("  ", ", ".join(sorted(fields)))

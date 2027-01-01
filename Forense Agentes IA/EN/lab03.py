# Clock offset between the gateway and the traces
from datetime import datetime
from statistics import median
from common import load

H = datetime.fromisoformat
trace = {}
for s in load("spans.jsonl"):
    c = s["attributes"].get("gen_ai.tool.call.id")
    if c:
        trace[c] = H(s["start"])
diffs = []
for g in load("gateway.jsonl"):
    d = (H(g["ts"]) - trace[g["call_id"]]).total_seconds()
    diffs.append(d)
    print(g["call_id"], g["tool"], d)
print("Pairs:", len(diffs), "|", "median:", median(diffs),
      "s |", "range:", min(diffs), "to", max(diffs))

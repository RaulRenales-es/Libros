# Single timeline, with the clock corrected
import csv
from datetime import datetime, timedelta
from common import BASE, load

OFFSET = 94.1
ev = []
for x in load("transcript.jsonl"):
    if x["role"] in ("user", "assistant", "context"):
        ev.append((x["ts"], "transcript", x["role"]
                   + ": " + x["text"]))
for x in load("gateway.jsonl"):
    h = (datetime.fromisoformat(x["ts"])
         - timedelta(seconds=OFFSET)).isoformat()
    ev.append((h, "gateway", x["call_id"] + " "
               + x["tool"]))
for x in load("approvals.jsonl"):
    ev.append((x["decided_at"], "approvals",
               x["user"] + " " + x["decision"] + " "
               + x["call_id"]))
for x in load("audit.jsonl"):
    if x["actor"] != "LINCE":
        ev.append((x["ts"], "audit", x["actor"] + " "
                   + x["event"] + " " + x["object"]))
with open(BASE / "erp.csv", encoding="utf-8") as f:
    for x in csv.DictReader(f):
        ev.append((x["ts"], "erp", x["actor"] + " "
                   + x["event"] + " " + x["supplier"]))
for h, f, d in sorted(ev):
    print(h[5:19].replace("T", " "), f"{f:<11}", d[:44])

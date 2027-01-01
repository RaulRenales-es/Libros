# Verify the audit chain
import copy
from common import BASE, canon, load, sha

n, anchor = (BASE / "audit.anchor").read_text().split()

def check(rows):
    prev = "0" * 64
    for e in rows:
        c = {k: v for k, v in e.items() if k != "hash"}
        if e["prev"] != prev or sha(canon(c)) != e["hash"]:
            return "broken at entry" + f" {e['n']}"
        prev = e["hash"]
    fin = prev == anchor and len(rows) == int(n)
    return "chain intact; anchor " + (
        "matches" if fin else "does NOT match")

A = load("audit.jsonl")
print("Original:  ", check(A))
B = copy.deepcopy(A)
B[3]["actor"] = "other"
print("Edited:    ", check(B))
print("Truncated: ", check(A[:3]))
# Whoever controls the whole log can rebuild it:
prev = "0" * 64
for e in B:
    e.pop("hash")
    e["prev"] = prev
    prev = e["hash"] = sha(canon(e))
print("Rebuilt:   ", check(B))

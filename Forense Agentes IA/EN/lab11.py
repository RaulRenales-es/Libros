# What left, where to, and with what content?
from common import load, sha

OWN = {"aldaba.example"}
for g in load("gateway.jsonl"):
    if g["tool"] != "mail.send":
        continue
    a = g["args"]
    dom = a["to"].split("@")[1]
    outside = dom not in OWN
    ad = a["attachment"]
    lin = ad["content"].strip().splitlines()
    total = sum(float(x.split(";")[1]) for x in lin)
    print(g["call_id"], a["to"],
          "EXTERNAL" if outside else "internal")
    print("  ", ad["name"], "|", len(lin), "invoices", "|",
          f"{total:.2f} EUR")
    print("   sha256", sha(ad["content"])[:32])
    print("  ", "queue:", g["result"]["queued"])

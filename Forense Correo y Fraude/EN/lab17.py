from collections import Counter
from common import *

B = "bank"
accts = {x["account"]
           for x in read_csv(B, "holders.csv")}
moves = [(iso(m["time"]), m["from"],
        m["to"], cents(m["amount"]))
       for m in read_csv(B, "movements.csv")]


def held(t):
    # What was still in the five accounts if all of them stop at t
    paid, s = 0, Counter()
    for f, a, b, c in moves:
        if f <= t:
            paid += c * (a == "VC")
            s[a] -= c
            s[b] += c
    return paid, sum(s[k] for k in accts)


av = read_json(B, "notices.json")
for t, what in (
        ("2026-11-13T15:45:00Z", "25 minutes after the first payment"),
        ("2026-11-16T08:12:29Z", "first reminder, hidden"),
        ("2026-11-18T16:00:00Z", "8 minutes after the second payment"),
        ("2026-11-20T09:45:14Z", "second reminder, hidden"),
        (av["customer_notice"],
         "call to the bank"),
        (av["freeze"], "actual freeze")):
    p, q = held(iso(t))
    print(stamp(t), what)
    print("   ", euros(q), "of", euros(p), f"({q / p:.0%})")

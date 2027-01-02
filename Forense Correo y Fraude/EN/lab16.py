from collections import Counter
from common import *

B = "bank"
DE, A, H = "from", "to", "time"
holders = {x["account"]: x
       for x in read_csv(B, "holders.csv")}
balance = Counter({k: cents(x["opening"])
                 for k, x in holders.items()})
opening, gone, arrived = sum(balance.values()), Counter(), {}
for m in read_csv(B, "movements.csv"):
    c, t = cents(m["amount"]), iso(m[H])
    a, b = m[DE], m[A]
    if a in holders:
        balance[a] -= c
        assert balance[a] >= 0
    else:
        gone["VC"] -= c
    if b in holders:
        balance[b] += c
        arrived.setdefault(b, t)
    else:
        gone[b] += c
    delay = f"{(t - arrived[a]).total_seconds() / 60:>7.0f} min" \
        if a in arrived else " " * 11
    print(stamp(t), f"{a:>2} → {b:<10} {euros(c):>10} {delay}")
print()
for k, x in holders.items():
    print(k, f"{x['holder']:<21} {euros(balance[k]):>10}")
left = sum(balance.values()) - opening
for k in gone:
    print(f"{k:<23} {euros(gone[k]):>13}")
print("left of the company's:", euros(left),
      "·", "balances:", left + sum(gone.values()) == 0)

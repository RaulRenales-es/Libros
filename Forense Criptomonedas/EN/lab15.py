from common import *

C, H = "account", "time"
accounts = {c[C]: c for c in read_csv(
    "cambrea", "accounts.csv")}
logins = read_csv("cambrea", "logins.csv")
support = {s["ip"]: s["technician"] for s in read_csv(
    "company", "support.csv")}
chain = {x["txid"] for x in btc_txs()} | {
    r["transactionHash"] for r in read_json(
        "eth", "receipts.json")}
for n, c in accounts.items():
    theirs = [m for m in read_csv("cambrea", "movements.csv") if m[C] == n]
    if not theirs:
        continue
    print(n, c["holder"], "·", "opened",
          c["opened"])
    for m in theirs:
        last = max((a for a in logins if a[C] == n and iso(a[H]) <= iso(m[H])),
                  key=lambda a: a[H])
        print("  ", stamp(m[H]), f"{m['type']:<13}",
              f"{m['amount']:>11}",
              f"{m['asset']:<4}",
              "on chain " if m["txid"] in chain
              else "-        ", last["ip"], support.get(last["ip"], ""))

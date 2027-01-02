from common import *

rows = read_csv("tron", "transfers.csv")
x = next(t for t in btc_txs()
         if any("scriptpubkey" in s for s in t["vout"]))
memo = next(s for s in x["vout"] if "scriptpubkey" in s)
K = bytes.fromhex(memo["scriptpubkey"])[2:].decode().split(":")[2]
DE, A, Q = "from", "to", "usdt"
moves = [f for f in rows if K in (f[DE], f[A])]
TAINTED = Decimal("54920.84")
methods = ("FIFO", "LIFO", "pro rata",
           "clean first")
print(f"{'':<15}", *(f"{short(f[A], 3):>10}" for f in moves if f[DE] == K),
      f"{'left':>10}")
for m in methods:
    lots, outs = [], []
    for f in moves:
        v = Decimal(f[Q])
        if f[A] == K:
            lots.append([v, v == TAINTED])
            continue
        total = sum(a for a, _ in lots)
        if m == methods[2]:
            bad_part = sum(a for a, s in lots if s) * v / total
            lots = [[a * (1 - v / total), s] for a, s in lots]
        else:
            # Spending order: oldest, newest, or clean money first
            order = {0: lots, 1: lots[::-1],
                     3: sorted(lots, key=lambda z: z[1])}
            bad_part = Decimal(0)
            for z in order[methods.index(m)]:
                use = min(z[0], v)
                z[0], v = z[0] - use, v - use
                bad_part += use if z[1] else 0
        outs.append(bad_part)
    outs.append(sum(a for a, s in lots if s))
    print(f"{m:<15}", *(f"{v:>10.2f}" for v in outs))

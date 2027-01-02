from comun import *

filas = lee_csv("tron", "transferencias.csv")
x = next(t for t in txs_btc()
         if any("scriptpubkey" in s for s in t["vout"]))
memo = next(s for s in x["vout"] if "scriptpubkey" in s)
K = bytes.fromhex(memo["scriptpubkey"])[2:].decode().split(":")[2]
DE, A, Q = "de", "a", "usdt"
mov = [f for f in filas if K in (f[DE], f[A])]
SUCIO = Decimal("54920.84")
metodos = ("FIFO", "LIFO", "proporcional",
           "limpio primero")
print(f"{'':<15}", *(f"{corta(f[A], 3):>10}" for f in mov if f[DE] == K),
      f"{'queda':>10}")
for m in metodos:
    lotes, sal = [], []
    for f in mov:
        v = Decimal(f[Q])
        if f[A] == K:
            lotes.append([v, v == SUCIO])
            continue
        total = sum(a for a, _ in lotes)
        if m == metodos[2]:
            malo = sum(a for a, s in lotes if s) * v / total
            lotes = [[a * (1 - v / total), s] for a, s in lotes]
        else:
            # Orden de gasto: antiguo, reciente o primero lo limpio
            orden = {0: lotes, 1: lotes[::-1],
                     3: sorted(lotes, key=lambda z: z[1])}
            malo = Decimal(0)
            for z in orden[metodos.index(m)]:
                usa = min(z[0], v)
                z[0], v = z[0] - usa, v - usa
                malo += usa if z[1] else 0
        sal.append(malo)
    sal.append(sum(a for a, s in lotes if s))
    print(f"{m:<15}", *(f"{v:>10.2f}" for v in sal))

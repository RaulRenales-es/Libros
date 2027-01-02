from collections import Counter
from comun import *

B = "banco"
DE, A, H = "origen", "destino", "hora"
tit = {x["cuenta"]: x
       for x in lee_csv(B, "titulares.csv")}
saldo = Counter({k: centimos(x["saldo_previo"])
                 for k, x in tit.items()})
previo, fuera, entro = sum(saldo.values()), Counter(), {}
for m in lee_csv(B, "movimientos.csv"):
    c, t = centimos(m["importe"]), iso(m[H])
    a, b = m[DE], m[A]
    if a in tit:
        saldo[a] -= c
        assert saldo[a] >= 0
    else:
        fuera["VC"] -= c
    if b in tit:
        saldo[b] += c
        entro.setdefault(b, t)
    else:
        fuera[b] += c
    plazo = f"{(t - entro[a]).total_seconds() / 60:>7.0f} min" \
        if a in entro else " " * 11
    print(hora(t), f"{a:>2} → {b:<10} {euros(c):>10} {plazo}")
print()
for k, x in tit.items():
    print(k, f"{x['titular']:<21} {euros(saldo[k]):>10}")
queda = sum(saldo.values()) - previo
for k in fuera:
    print(f"{k:<23} {euros(fuera[k]):>13}")
print("queda de la empresa:", euros(queda),
      "·", "cuadra:", queda + sum(fuera.values()) == 0)

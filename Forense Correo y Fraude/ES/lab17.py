from collections import Counter
from comun import *

B = "banco"
cuentas = {x["cuenta"]
           for x in lee_csv(B, "titulares.csv")}
mov = [(iso(m["hora"]), m["origen"],
        m["destino"], centimos(m["importe"]))
       for m in lee_csv(B, "movimientos.csv")]


def retenido(t):
    # Lo que seguía en las cinco cuentas si todas se paran en t
    pagado, s = 0, Counter()
    for f, a, b, c in mov:
        if f <= t:
            pagado += c * (a == "VC")
            s[a] -= c
            s[b] += c
    return pagado, sum(s[k] for k in cuentas)


av = lee_json(B, "avisos.json")
for t, que in (
        ("2026-11-13T15:45:00Z", "25 minutos tras el primer pago"),
        ("2026-11-16T08:12:29Z", "primer recordatorio, escondido"),
        ("2026-11-18T16:00:00Z", "8 minutos tras el segundo pago"),
        ("2026-11-20T09:45:14Z", "segundo recordatorio, escondido"),
        (av["aviso_cliente"],
         "llamada al banco"),
        (av["bloqueo"], "bloqueo real")):
    p, q = retenido(iso(t))
    print(hora(t), que)
    print("   ", euros(q), "de", euros(p), f"({q / p:.0%})")

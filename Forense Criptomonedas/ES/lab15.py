from comun import *

C, H = "cuenta", "hora"
cuentas = {c[C]: c for c in lee_csv(
    "cambrea", "cuentas.csv")}
acc = lee_csv("cambrea", "accesos.csv")
sop = {s["ip"]: s["tecnico"] for s in lee_csv(
    "empresa", "soporte.csv")}
cadena = {x["txid"] for x in txs_btc()} | {
    r["transactionHash"] for r in lee_json(
        "eth", "recibos.json")}
for n, c in cuentas.items():
    suyos = [m for m in lee_csv("cambrea", "movimientos.csv") if m[C] == n]
    if not suyos:
        continue
    print(n, c["titular"], "·", "alta",
          c["alta"])
    for m in suyos:
        ult = max((a for a in acc if a[C] == n and iso(a[H]) <= iso(m[H])),
                  key=lambda a: a[H])
        print("  ", hora(m[H]), f"{m['tipo']:<13}",
              f"{m['importe']:>11}",
              f"{m['activo']:<4}",
              "en cadena" if m["txid"] in cadena
              else "-        ", ult["ip"], sop.get(ult["ip"], ""))

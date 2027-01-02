from datetime import timedelta
from comun import *

x = next(t for t in txs_btc()
         if any("scriptpubkey" in s for s in t["vout"]))
memo = next(s for s in x["vout"] if "scriptpubkey" in s)
memo = bytes.fromhex(memo["scriptpubkey"])[2:].decode()
t0 = datetime.fromtimestamp(x["status"]["block_time"], UTC)
sat = x["vout"][0]["value"]
# Cambio del servicio a esa hora y comisión: datos del caso
espera = float(sat / 10**8 * 92180 * 0.993)
print("Entran", btc(sat), "BTC ·", hora(t0.isoformat()), "·",
      "se esperan", f"{espera:.2f} USDT")
filas = lee_csv("tron", "transferencias.csv")
for horas, tol in ((18, .20), (12, .10), (4, .05), (1, .001)):
    c = [f for f in filas
         if t0 <= iso(f["hora"]) <= t0 + timedelta(hours=horas)
         and abs(float(f["usdt"]) / espera - 1) <= tol]
    print(f"  {horas:>2} h ±{tol:.1%}",
          "candidatas:", len(c))
destino = memo.split(":")[2]
print("Memo:", memo[:12] + corta(destino))
print("Única candidata = destino del memo:", c[0]["a"] == destino)

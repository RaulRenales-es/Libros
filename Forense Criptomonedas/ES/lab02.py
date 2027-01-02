from comun import *

# La transacción con tres entradas y una sola salida
x = next(t for t in txs_btc() if len(t["vin"]) == 3
         and len(t["vout"]) == 1)
print("txid", x["txid"][:32] + "…")
print("bloque", x["status"]["block_height"], "·",
      hora(x["status"]["block_time"]), "UTC")
for e in x["vin"]:
    print("  entra", btc(e["prevout"]["value"]),
          corta(dir_ent(e)))
for s in x["vout"]:
    print("  sale ", btc(s["value"]), corta(dir_sal(s)))
ent = sum(e["prevout"]["value"] for e in x["vin"])
sal = sum(s["value"] for s in x["vout"])
print("  comisión", btc(ent - sal), ent - sal == x["fee"])

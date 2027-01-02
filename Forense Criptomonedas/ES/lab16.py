from comun import *

a = lee_json("acta_incautacion.json")
TX = {x["txid"]: x for x in txs_btc()}
dst = a["destino"]
ok = nombres().get(dst) == "Custodia judicial"
print("El destino es el de la resolución:", ok)
com = llega = 0
for k in ("prueba", "total"):
    x = TX[a[k]]
    v = sum(s["value"] for s in x["vout"] if dir_sal(s) == dst)
    com, llega = com + x["fee"], llega + v
    print(f"{k:<7}", hora(x["status"]["block_time"]), btc(v),
          "comisión", btc(x["fee"]), "·",
          "salidas a otros:",
          sum(dir_sal(s) != dst for s in x["vout"]))
dec = a["saldo_declarado"]
print("Saldo del acta   ", btc(dec))
print("Llega + comisión ", btc(llega + com),
      llega + com == dec)
gastadas = {(e["txid"], e["vout"]) for x in TX.values() for e in x["vin"]}
print("Custodia intacta:", not any(
    (x["txid"], n) in gastadas for x in TX.values()
    for n, s in enumerate(x["vout"]) if dir_sal(s) == dst))

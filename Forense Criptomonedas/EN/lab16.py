from common import *

a = read_json("seizure_record.json")
TX = {x["txid"]: x for x in btc_txs()}
dst = a["destination"]
ok = names().get(dst) == "Court custody"
print("The destination is the one in the order:", ok)
fees = received = 0
for k in ("test", "total"):
    x = TX[a[k]]
    v = sum(s["value"] for s in x["vout"] if out_addr(s) == dst)
    fees, received = fees + x["fee"], received + v
    print(f"{k:<7}", stamp(x["status"]["block_time"]), btc(v),
          "fee", btc(x["fee"]), "·",
          "outputs to others:",
          sum(out_addr(s) != dst for s in x["vout"]))
declared = a["declared_balance"]
print("Recorded balance ", btc(declared))
print("Received + fees  ", btc(received + fees),
      received + fees == declared)
spent = {(e["txid"], e["vout"]) for x in TX.values() for e in x["vin"]}
print("Custody untouched:", not any(
    (x["txid"], n) in spent for x in TX.values()
    for n, s in enumerate(x["vout"]) if out_addr(s) == dst))

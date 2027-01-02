from common import *

# The transaction with three inputs and a single output
x = next(t for t in btc_txs() if len(t["vin"]) == 3
         and len(t["vout"]) == 1)
print("txid", x["txid"][:32] + "…")
print("block", x["status"]["block_height"], "·",
      stamp(x["status"]["block_time"]), "UTC")
for e in x["vin"]:
    print("  in   ", btc(e["prevout"]["value"]),
          short(in_addr(e)))
for s in x["vout"]:
    print("  out  ", btc(s["value"]), short(out_addr(s)))
ins = sum(e["prevout"]["value"] for e in x["vin"])
outs = sum(s["value"] for s in x["vout"])
print("  fee", btc(ins - outs), ins - outs == x["fee"])

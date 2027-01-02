from common import *

TX, NOM = btc_txs(), names()
spent_by = {(e["txid"], e["vout"]): x for x in TX for e in x["vin"]}
theft = next(x for x in TX if len(x["vin"]) == 3 and len(x["vout"]) == 1)


def follow(x, level=0):
    for n, s in enumerate(x["vout"]):
        d = out_addr(s)
        if d is None:
            continue
        nxt = spent_by.get((x["txid"], n))
        print("  " * level + btc(s["value"]), short(d),
              NOM.get(d, ""), end="")
        if d in NOM:
            # A service pools everyone's funds: stop here
            print(" · STOP")
        elif nxt and len(nxt["vin"]) > 3:
            print(" · enters a mix")
        elif nxt:
            print(" ·", stamp(nxt["status"]["block_time"]))
            follow(nxt, level + 1)
        else:
            print(" · unspent")


print("Theft", stamp(theft["status"]["block_time"]))
follow(theft)

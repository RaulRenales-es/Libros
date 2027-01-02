from keys import *
from common import *

c = read_json("laptop", "telares.wallet")
k = c["keystore"]
print("Created:", c["created"])
print("Does it hold a private key?",
      "yes" if k["xprv"] else "no")
q, chain = read_pub(k["xpub"])
balance = {}
for t in btc_txs():
    for s in t["vout"]:
        d = out_addr(s)
        balance[d] = balance.get(d, 0) + s["value"]
for branch in (0, 1):
    qr, cr = child_pub(q, chain, branch)
    for i in range(4):
        d = btc_addr(child_pub(qr, cr, i)[0])
        v = btc(balance[d]) if d in balance else "unused"
        print(f"  {branch}/{i} {short(d)} {v:<11}", c["labels"].get(d, ""))

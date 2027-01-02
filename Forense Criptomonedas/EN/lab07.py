import re
from keys import *
from common import *

t = path("laptop",
         "recovered_0412.txt").read_text("utf-8")
words = next(f for f in (re.findall(r"[a-z]+", x)[-12:]
                       for x in t.splitlines()) if phrase_ok(f))
m = master(words)
received, spent_by = {}, {}
for x in btc_txs():
    for s in x["vout"]:
        received.setdefault(out_addr(s), []).append((x, s["value"]))
    for e in x["vin"]:
        spent_by[in_addr(e)] = x
theft = next(x for x in btc_txs() if len(x["vin"]) == 3
            and len(x["vout"]) == 1)
for branch in (0, 1):
    acct, empty, i = derive(m, f"84'/1'/0'/{branch}"), 0, 0
    # Search until 20 consecutive unused addresses are found
    while empty < 20:
        d = btc_addr(mul(child(*acct, i)[0]))
        empty = 0 if d in received else empty + 1
        for x, v in received.get(d, []):
            print(f"{branch}/{i} {short(d)} {btc(v)}",
                  stamp(x["status"]["block_time"]),
                  "← theft" if x is theft else "")
        i += 1

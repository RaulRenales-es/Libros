import re
from keys import *
from common import *

# True change: internal addresses derived from the seeds
q, c = read_pub(read_json("laptop",
                        "telares.wallet")["keystore"]["xpub"])
r = child_pub(q, c, 1)
change = {btc_addr(child_pub(*r, i)[0]) for i in range(5)}
t = path("laptop",
         "recovered_0412.txt").read_text("utf-8")
words = next(f for f in (re.findall(r"[a-z]+", x)[-12:]
                       for x in t.splitlines()) if phrase_ok(f))
n = derive(master(words), "84'/1'/0'/1")
change |= {btc_addr(mul(child(*n, i)[0])) for i in range(5)}

seen = set()
print("block   fresh format  round    chosen   correct?")
for x in btc_txs():
    outs = [s for s in x["vout"] if out_addr(s)]
    if x["vin"] and len(outs) == 2:
        kind = in_addr(x["vin"][0])[:2]
        tests = [[out_addr(s) not in seen,
                  out_addr(s)[:2] == kind,
                  s["value"] % 10000 != 0] for s in outs]
        votes = [a for a in zip(*tests)]
        mark = ["-" if a == b else "AB"[b] for a, b in votes]
        pts = [sum(o) for o in tests]
        pick = "-" if pts[0] == pts[1] else "AB"[pts[1] > pts[0]]
        truth = "AB"[out_addr(outs[1]) in change]
        print(x["status"]["block_height"], " ", "      ".join(mark),
              "       ", pick, "      ", "yes" if pick == truth
              else "NO" if pick != "-" else "no call")
    seen |= {out_addr(s) for s in outs}

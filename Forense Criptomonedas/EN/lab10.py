from collections import Counter
from common import *

TX, NOM = btc_txs(), names()
theft = next(x for x in TX if len(x["vin"]) == 3 and len(x["vout"]) == 1)
thief = out_addr(theft["vout"][0])
IRENE = next(d for d, n in NOM.items() if n.startswith("Irene"))


def is_mix(x):
    # Three or more identical outputs and three or more possible owners
    times = Counter(s["value"] for s in x["vout"]).most_common(1)[0][1]
    return times >= 3 and len({in_addr(e) for e in x["vin"]}) >= 3


def clusters(exclude):
    head = {}

    def find(a):
        while head.setdefault(a, a) != a:
            a = head[a]
        return a

    for x in TX:
        if exclude and is_mix(x):
            continue
        ins = [in_addr(e) for e in x["vin"]]
        outs = [out_addr(s) for s in x["vout"] if out_addr(s)]
        # If one of two outputs is a known third party, the other is change
        if ins and len(outs) == 2 and sum(d in NOM for d in outs) == 1:
            ins.append(next(d for d in outs if d not in NOM))
        for d in ins[1:]:
            head[find(d)] = find(ins[0])
    for x in TX:
        for s in x["vout"]:
            if out_addr(s):
                find(out_addr(s))
    res = {}
    for d in head:
        res.setdefault(find(d), set()).add(d)
    return [g for g in res.values() if len(g) > 1]


for ex in (False, True):
    g = clusters(ex)
    print("Mixes excluded:",
          "yes" if ex else "no", "·",
          "clusters:", sorted(map(len, g), reverse=True))
    print("  Irene and the thief together?",
          "yes" if any({IRENE, thief} <= x for x in g) else "no")

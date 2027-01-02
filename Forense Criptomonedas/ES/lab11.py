from claves import eip55, keccak
from comun import *

TEMA = {"0x" + keccak(f.encode()).hex(): n for n, f in (
    ("Transfer", "Transfer(address,address,uint256)"),
    ("Approval", "Approval(address,address,uint256)"),
    ("BlackList", "AddedBlackList(address)"))}
tok = lee_json("eth", "tokens.json")


def dire(t):
    return eip55(bytes.fromhex(t[-40:]))


for r in lee_json("eth", "recibos.json"):
    t = hora(int(r["blockTimestamp"], 16))
    if int(r["value"], 16):
        print(t, "ETH", int(r["value"], 16) / 10**18,
              corta(r["from"], 4), "→", corta(r["to"], 4))
    for g in r["logs"]:
        n = TEMA[g["topics"][0]]
        firma = corta(r["from"], 4)
        s = tok.get(g["address"], {"symbol": "FALSO"})["symbol"]
        if n == "BlackList":
            print(t, s, n, corta(dire(g["data"]), 4))
            continue
        a, b = (corta(dire(x), 4) for x in g["topics"][1:])
        v = int(g["data"], 16)
        v = "sin límite" if v > 2**255 else v // 10**6
        print(t, s, n, a, "→", b, v,
              "" if firma == a else "· firma " + firma)

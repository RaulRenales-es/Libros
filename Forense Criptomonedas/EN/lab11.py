from keys import eip55, keccak
from common import *

TOPIC = {"0x" + keccak(f.encode()).hex(): n for n, f in (
    ("Transfer", "Transfer(address,address,uint256)"),
    ("Approval", "Approval(address,address,uint256)"),
    ("BlackList", "AddedBlackList(address)"))}
tok = read_json("eth", "tokens.json")


def addr(t):
    return eip55(bytes.fromhex(t[-40:]))


for r in read_json("eth", "receipts.json"):
    t = stamp(int(r["blockTimestamp"], 16))
    if int(r["value"], 16):
        print(t, "ETH", int(r["value"], 16) / 10**18,
              short(r["from"], 4), "→", short(r["to"], 4))
    for g in r["logs"]:
        n = TOPIC[g["topics"][0]]
        signer = short(r["from"], 4)
        s = tok.get(g["address"], {"symbol": "FAKE"})["symbol"]
        if n == "BlackList":
            print(t, s, n, short(addr(g["data"]), 4))
            continue
        a, b = (short(addr(x), 4) for x in g["topics"][1:])
        v = int(g["data"], 16)
        v = "unlimited" if v > 2**255 else v // 10**6
        print(t, s, n, a, "→", b, v,
              "" if signer == a else "· signed by " + signer)

from keys import sha2
from common import *


def parse(c):
    b = bytes.fromhex(c)
    exp, coef = b[75], int.from_bytes(b[72:75], "little")
    return {"prev": b[4:36], "root": b[36:68],
            "t": int.from_bytes(b[68:72], "little"),
            "target": coef << 8 * (exp - 3), "hash": sha2(b)}


# First, the real Bitcoin block number 0, whose hash is well known
GEN = ("01000000" + "00" * 32
       + "3ba3edfd7a7b12b27ac72c3e67768f617fc81bc3888a51323a9fb8aa4b1e5e4a"
       + "29ab5f49" + "ffff001d" + "1dac2b7c")
print("real block 0: ", parse(GEN)["hash"][::-1].hex())

d = read_json("btc", "headers.json")
heads, pr = d["headers"], d["proof"]
h, pos = bytes.fromhex(pr["txid"]), pr["pos"]
for other in map(bytes.fromhex, pr["merkle"]):
    h = sha2(other + h if pos & 1 else h + other)
    pos >>= 1
before = None
for c in heads:
    b = parse(c["hex"])
    if before is None:
        print("the transaction is in the block:", h == b["root"])
    link = before is None or b["prev"] == before
    work = int.from_bytes(b["hash"], "little") < b["target"]
    print(c["height"], stamp(b["t"]),
          "link", link, "work", work)
    before = b["hash"]

from keys import eip55
from common import *

tok = read_json("eth", "tokens.json")
moves = []
for r in read_json("eth", "receipts.json"):
    for g in r["logs"]:
        if len(g["topics"]) == 3 and g["topics"][0][2:6] == "ddf2":
            a, b = (eip55(bytes.fromhex(x[-40:])) for x in g["topics"][1:])
            moves.append((int(r["blockTimestamp"], 16), r["from"], a, b,
                        int(g["data"], 16) / 10**6, g["address"] in tok))
trusted = []
for t, signer, a, b, v, genuine in moves:
    twin = next((f for f in trusted if f != b and f[:6].lower() == b[:6].lower()
                   and f[-4:].lower() == b[-4:].lower()), None)
    if twin:
        print(stamp(t), f"{v:g}", "real token" if genuine
              else "fake token", "·",
              "signed by the holder" if signer == a
              else "signed by someone else")
        print("   ", "paid to: ", b)
        print("   ", "mimics:  ", twin)
    elif signer == a and genuine and v:
        trusted.append(b)

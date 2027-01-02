from claves import eip55
from comun import *

tok = lee_json("eth", "tokens.json")
mov = []
for r in lee_json("eth", "recibos.json"):
    for g in r["logs"]:
        if len(g["topics"]) == 3 and g["topics"][0][2:6] == "ddf2":
            a, b = (eip55(bytes.fromhex(x[-40:])) for x in g["topics"][1:])
            mov.append((int(r["blockTimestamp"], 16), r["from"], a, b,
                        int(g["data"], 16) / 10**6, g["address"] in tok))
fiables = []
for t, firma, a, b, v, bueno in mov:
    gemela = next((f for f in fiables if f != b and f[:6].lower() == b[:6].lower()
                   and f[-4:].lower() == b[-4:].lower()), None)
    if gemela:
        print(hora(t), f"{v:g}", "token real" if bueno
              else "token falso", "·",
              "firma el titular" if firma == a
              else "firma otro")
        print("   ", "pagado a:", b)
        print("   ", "imita a: ", gemela)
    elif firma == a and bueno and v:
        fiables.append(b)

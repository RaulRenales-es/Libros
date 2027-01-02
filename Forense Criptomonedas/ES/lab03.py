from claves import sha2
from comun import *


def lee(c):
    b = bytes.fromhex(c)
    exp, coef = b[75], int.from_bytes(b[72:75], "little")
    return {"previo": b[4:36], "raiz": b[36:68],
            "t": int.from_bytes(b[68:72], "little"),
            "meta": coef << 8 * (exp - 3), "hash": sha2(b)}


# Primero, el bloque real número 0 de Bitcoin, de hash conocido
GEN = ("01000000" + "00" * 32
       + "3ba3edfd7a7b12b27ac72c3e67768f617fc81bc3888a51323a9fb8aa4b1e5e4a"
       + "29ab5f49" + "ffff001d" + "1dac2b7c")
print("bloque 0 real:", lee(GEN)["hash"][::-1].hex())

d = lee_json("btc", "cabeceras.json")
cab, pr = d["cabeceras"], d["prueba"]
h, pos = bytes.fromhex(pr["txid"]), pr["pos"]
for otro in map(bytes.fromhex, pr["merkle"]):
    h = sha2(otro + h if pos & 1 else h + otro)
    pos >>= 1
antes = None
for c in cab:
    b = lee(c["hex"])
    if antes is None:
        print("la transacción está en el bloque:", h == b["raiz"])
    enlace = antes is None or b["previo"] == antes
    trabajo = int.from_bytes(b["hash"], "little") < b["meta"]
    print(c["altura"], hora(b["t"]),
          "enlace", enlace, "trabajo", trabajo)
    antes = b["hash"]

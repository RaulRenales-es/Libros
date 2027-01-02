from claves import *
from comun import *

c = lee_json("equipo", "telares.wallet")
k = c["keystore"]
print("Creada:", c["creado"])
print("¿Guarda clave privada?",
      "sí" if k["xprv"] else "no")
q, cad = lee_pub(k["xpub"])
saldo = {}
for t in txs_btc():
    for s in t["vout"]:
        d = dir_sal(s)
        saldo[d] = saldo.get(d, 0) + s["value"]
for rama in (0, 1):
    qr, cr = hijo_pub(q, cad, rama)
    for i in range(4):
        d = dir_btc(hijo_pub(qr, cr, i)[0])
        v = btc(saldo[d]) if d in saldo else "sin uso"
        print(f"  {rama}/{i} {corta(d)} {v:<11}", c["labels"].get(d, ""))

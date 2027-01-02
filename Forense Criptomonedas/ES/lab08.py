from comun import *

TX, NOM = txs_btc(), nombres()
gasta = {(e["txid"], e["vout"]): x for x in TX for e in x["vin"]}
robo = next(x for x in TX if len(x["vin"]) == 3 and len(x["vout"]) == 1)


def sigue(x, nivel=0):
    for n, s in enumerate(x["vout"]):
        d = dir_sal(s)
        if d is None:
            continue
        sig = gasta.get((x["txid"], n))
        print("  " * nivel + btc(s["value"]), corta(d),
              NOM.get(d, ""), end="")
        if d in NOM:
            # Un servicio mezcla fondos de todos: aquí se para
            print(" · PARAR")
        elif sig and len(sig["vin"]) > 3:
            print(" · entra en una mezcla")
        elif sig:
            print(" ·", hora(sig["status"]["block_time"]))
            sigue(sig, nivel + 1)
        else:
            print(" · sin gastar")


print("Sustracción", hora(robo["status"]["block_time"]))
sigue(robo)

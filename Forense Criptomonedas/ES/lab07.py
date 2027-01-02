import re
from claves import *
from comun import *

t = ruta("equipo",
         "recuperado_0412.txt").read_text("utf-8")
pal = next(f for f in (re.findall(r"[a-z]+", x)[-12:]
                       for x in t.splitlines()) if frase_ok(f))
m = maestra(pal)
entra, gasta = {}, {}
for x in txs_btc():
    for s in x["vout"]:
        entra.setdefault(dir_sal(s), []).append((x, s["value"]))
    for e in x["vin"]:
        gasta[dir_ent(e)] = x
robo = next(x for x in txs_btc() if len(x["vin"]) == 3
            and len(x["vout"]) == 1)
for rama in (0, 1):
    cta, vacias, i = deriva(m, f"84'/1'/0'/{rama}"), 0, 0
    # Se busca hasta encontrar 20 direcciones seguidas sin uso
    while vacias < 20:
        d = dir_btc(por(hijo(*cta, i)[0]))
        vacias = 0 if d in entra else vacias + 1
        for x, v in entra.get(d, []):
            print(f"{rama}/{i} {corta(d)} {btc(v)}",
                  hora(x["status"]["block_time"]),
                  "← sustracción" if x is robo else "")
        i += 1

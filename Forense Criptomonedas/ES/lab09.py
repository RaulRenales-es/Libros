import re
from claves import *
from comun import *

# Cambio verdadero: direcciones internas derivadas de las semillas
q, c = lee_pub(lee_json("equipo",
                        "telares.wallet")["keystore"]["xpub"])
r = hijo_pub(q, c, 1)
cambio = {dir_btc(hijo_pub(*r, i)[0]) for i in range(5)}
t = ruta("equipo",
         "recuperado_0412.txt").read_text("utf-8")
pal = next(f for f in (re.findall(r"[a-z]+", x)[-12:]
                       for x in t.splitlines()) if frase_ok(f))
n = deriva(maestra(pal), "84'/1'/0'/1")
cambio |= {dir_btc(por(hijo(*n, i)[0])) for i in range(5)}

vistas = set()
print("bloque  nueva formato redonda  elegida  ¿acierta?")
for x in txs_btc():
    sal = [s for s in x["vout"] if dir_sal(s)]
    if x["vin"] and len(sal) == 2:
        tipo = dir_ent(x["vin"][0])[:2]
        otras = [[dir_sal(s) not in vistas,
                  dir_sal(s)[:2] == tipo,
                  s["value"] % 10000 != 0] for s in sal]
        votos = [a for a in zip(*otras)]
        marca = ["-" if a == b else "AB"[b] for a, b in votos]
        pts = [sum(o) for o in otras]
        el = "-" if pts[0] == pts[1] else "AB"[pts[1] > pts[0]]
        cierto = "AB"[dir_sal(sal[1]) in cambio]
        print(x["status"]["block_height"], " ", "      ".join(marca),
              "       ", el, "      ", "sí" if el == cierto
              else "NO" if el != "-" else "no decide")
    vistas |= {dir_sal(s) for s in sal}

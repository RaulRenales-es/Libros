from claves import *
from comun import *

p = lee_json("papel", "transcripcion.json")
pal = p["palabras"]
buscada = p["direccion_conocida"]
hueco = pal.index(None)
validas = [w for w in PALABRAS
           if frase_ok(pal[:hueco] + [w] + pal[hueco+1:])]
print("Palabra que falta: la número", hueco + 1)
print("Candidatas:", len(PALABRAS))
print("Superan la suma de control:",
      len(validas))
for w in validas:
    m = maestra(pal[:hueco] + [w] + pal[hueco+1:])
    d = dir_btc(por(deriva(m, "84'/1'/0'/0/0")[0]))
    if d == buscada:
        print("Genera la dirección conocida:", w)

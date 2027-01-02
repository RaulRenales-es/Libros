from comun import *

BUENOS = ["orbaneja.example", "valdecierzo.example", "asofundi.example"]
# Letras de otros alfabetos que se dibujan igual. Lista mínima
IGUALES = str.maketrans("аеорсіј", "aeopcij")


def distancia(a, b):
    fila = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        nueva = [i]
        for j, y in enumerate(b, 1):
            nueva.append(min(nueva[-1] + 1, fila[j] + 1,
                             fila[j - 1] + (x != y)))
        fila = nueva
    return fila[-1]


vistos = {}
for nombre, m in correos():
    for campo in ("From", "Reply-To"):
        d = dominio(direccion(m, campo))
        vistos.setdefault(d, (nombre, entrada(m)[2]))
for r in lee_json("dominios.json"):
    d = r["ldhName"]
    if d in BUENOS:
        continue
    u = d.encode().decode("idna")
    cerca = min(BUENOS, key=lambda b: distancia(u, b))
    alta = iso(r["events"][0]["eventDate"])
    print(d, "(se ve " + u + ")" if u != d else "")
    print("   ", "alta", alta.date(), "·",
          "más parecido:", cerca,
          "a distancia", distancia(u, cerca))
    if u.translate(IGUALES) == cerca:
        print("   ", "idéntico a la vista")
    if d in vistos:
        n, t = vistos[d]
        print("   ", "primer uso:", n + ",",
              "días desde el alta:",
              (t - alta).days)

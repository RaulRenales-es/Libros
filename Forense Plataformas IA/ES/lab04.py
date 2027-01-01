from comun import *

chat = next(c for c in chats_gpt() if len(hojas(c)) > 1)
mapa = chat["mapping"]
activa = {n["id"] for n in rama(chat)}
print(chat["title"], "|", "nodos:", len(mapa),
      "|", "ramas:", len(hojas(chat)))


def pinta(i, nivel):
    n = mapa[i]
    m = n["message"]
    if m and m["weight"]:
        h = hora(epoch(m["create_time"]))[6:]
        marca = "*" if i in activa else " "
        print(f"{marca} {h} {'  ' * nivel}{m['author']['role'][:4]}: "
              f"{texto(n)[:42]}")
        nivel += 1
    for h in n["children"]:
        pinta(h, nivel)


pinta(next(i for i, n in mapa.items() if not n["parent"]), 0)
print("* rama que muestra la aplicación")

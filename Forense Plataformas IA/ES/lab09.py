import re
from comun import *

conocidos = {c["id"] for c in chats_gpt()}
Q = """SELECT v.id, v.visit_time, u.url, u.title
       FROM visits v JOIN urls u ON u.id = v.url ORDER BY v.id"""
for eq in ("ALM-OF12", "ALM-CO07"):
    print(eq)
    antes = None
    for i, us, url, tit in sql("navegador/"
                               + eq + "_History", Q):
        if antes and i - antes > 1:
            print("   ···", "faltan", i - antes - 1,
                  "identificadores")
        antes, nota = i, ""
        m = re.search(r"chatgpt\.com/(c|share)/([0-9a-f-]+)", url)
        if m and m[1] == "share":
            nota = "<- enlace compartido"
        elif m and m[2] not in conocidos:
            nota = "<- no está en la exportación"
        elif "utm_source=chatgpt.com" in url:
            nota = "<- etiqueta de ChatGPT"
        print("  ", i, hora(webkit(us)), tit[:30])
        if nota:
            print(" " * 8, nota)

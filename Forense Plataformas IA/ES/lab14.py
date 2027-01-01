import re
from comun import *


def grupos(t, n=5):
    p = re.findall(r"\w+", t.lower())
    return {" ".join(p[i:i + n]) for i in range(len(p) - n + 1)}


chat = next(c for c in chats_gpt() if len(hojas(c)) > 1)
ia = grupos(texto(chat["mapping"][chat["current_node"]]))
for f in sorted((EV / "ofertas").glob("*.txt")):
    suyo = grupos(f.read_text("utf-8"))
    iguales = ia & suyo
    print(f.stem, "| grupos comunes:",
          f"{len(iguales)}/{len(ia)} ({len(iguales) / len(ia):.0%})")
    for g in sorted(iguales)[:3]:
        print("   ·", g)

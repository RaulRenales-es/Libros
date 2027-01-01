from difflib import SequenceMatcher
from comun import *

cap = lee_json("captura",
               "transcripcion.json")
chat = next(c for c in chats_gpt() if c["title"] == cap["title"])
for hoja in hojas(chat):
    preg, resp = rama(chat, hoja)[-2:]
    actual = hoja == chat["current_node"]
    print("Rama activa" if actual else
          "Rama abandonada")
    for que, nodo, dice in (("pregunta", preg, cap["prompt"]),
                            ("respuesta", resp, cap["answer"])):
        r = SequenceMatcher(None, texto(nodo), dice, False).ratio()
        h = hora(epoch(nodo["message"]["create_time"]))
        print(f"   {que:<10}{h} ", "parecido",
              f"{r:.2f}")
sello = cap["file"].rsplit(".", 1)[0].split()[-2:]
local = datetime.strptime(" ".join(sello), "%Y-%m-%d %H%M%S")
print("Nombre del archivo:", local, "->",
      hora(local - timedelta(hours=1)), "UTC")

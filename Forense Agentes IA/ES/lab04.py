# Árbol de ejecución de una sesión
import sys
from comun import lee

ses = sys.argv[1] if len(sys.argv) > 1 else "S-1058"
sp = [s for s in lee("spans.jsonl")
      if s["span"].startswith(ses)]
def pinta(padre, nivel=0):
    for s in sorted((x for x in sp if x["parent"]
                     == padre), key=lambda x: x["start"]):
        c = s["attributes"].get("gen_ai.tool.call.id", "")
        print(s["start"][11:19], "  " * nivel
              + s["name"], c)
        pinta(s["span"], nivel + 1)
pinta(None)

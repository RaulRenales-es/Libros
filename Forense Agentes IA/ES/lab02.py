# Cobertura: qué hay y qué falta en cada fuente
import json
from comun import BASE

for p in sorted(BASE.glob("*.jsonl")):
    ok = mal = 0
    horas, campos = [], set()
    for linea in p.read_text("utf-8").splitlines():
        try:
            x = json.loads(linea)
        except json.JSONDecodeError:
            mal += 1
            continue
        ok += 1
        campos |= set(x)
        h = (x.get("ts") or x.get("start")
             or x.get("shown_at"))
        if h:
            horas.append(h)
    print(p.name, "|", ok, "válidas,", mal, "rotas")
    print("  ", min(horas)[:19], "->", max(horas)[:19])
    print("  ", ", ".join(sorted(campos)))

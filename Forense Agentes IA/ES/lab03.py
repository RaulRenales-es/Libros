# Desfase de reloj entre la pasarela y las trazas
from datetime import datetime
from statistics import median
from comun import lee

H = datetime.fromisoformat
traza = {}
for s in lee("spans.jsonl"):
    c = s["attributes"].get("gen_ai.tool.call.id")
    if c:
        traza[c] = H(s["start"])
dif = []
for g in lee("gateway.jsonl"):
    d = (H(g["ts"]) - traza[g["call_id"]]).total_seconds()
    dif.append(d)
    print(g["call_id"], g["tool"], d)
print("Pares:", len(dif), "|", "mediana:", median(dif),
      "s |", "rango:", min(dif), "a", max(dif))

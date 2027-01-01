# ¿Qué versión del documento leyó el agente?
from comun import BASE, lee, sha

for g in lee("gateway.jsonl"):
    if g["tool"] != "kb.search":
        continue
    doc, h = g["result"]["doc"], g["result"]["sha256"]
    print("Recuperado", doc, h[:16])
    for d in ("kb", "kb_copia"):
        b = (BASE / d / f"{doc}.md").read_bytes()
        s = "COINCIDE" if sha(b) == h else "distinto"
        print(f"  {d:<11}{sha(b)[:16]} {s}")
        print("   ", b.decode("utf-8").strip())

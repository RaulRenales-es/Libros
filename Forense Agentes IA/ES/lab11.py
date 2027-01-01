# ¿Qué salió, hacia dónde y con qué contenido?
from comun import lee, sha

DE_CASA = {"aldaba.example"}
for g in lee("gateway.jsonl"):
    if g["tool"] != "mail.send":
        continue
    a = g["args"]
    dom = a["to"].split("@")[1]
    fuera = dom not in DE_CASA
    ad = a["attachment"]
    lin = ad["content"].strip().splitlines()
    total = sum(float(x.split(";")[1]) for x in lin)
    print(g["call_id"], a["to"],
          "EXTERNO" if fuera else "interno")
    print("  ", ad["name"], "|", len(lin), "facturas", "|",
          f"{total:.2f} EUR")
    print("   sha256", sha(ad["content"])[:32])
    print("  ", "cola:", g["result"]["queued"])

# Verificar la cadena de auditoría
import copy
from comun import BASE, canon, lee, sha

n, ancla = (BASE / "audit.anchor").read_text().split()

def revisa(filas):
    previo = "0" * 64
    for e in filas:
        c = {k: v for k, v in e.items() if k != "hash"}
        if e["prev"] != previo or sha(canon(c)) != e["hash"]:
            return "rota en la entrada" + f" {e['n']}"
        previo = e["hash"]
    fin = previo == ancla and len(filas) == int(n)
    return "cadena íntegra; ancla " + (
        "coincide" if fin else "NO coincide")

A = lee("audit.jsonl")
print("Original:  ", revisa(A))
B = copy.deepcopy(A)
B[3]["actor"] = "otro"
print("Editada:   ", revisa(B))
print("Recortada: ", revisa(A[:3]))
# Quien controla todo el registro puede rehacerlo:
previo = "0" * 64
for e in B:
    e.pop("hash")
    e["prev"] = previo
    previo = e["hash"] = sha(canon(e))
print("Rehecha:   ", revisa(B))

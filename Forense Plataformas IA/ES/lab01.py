import hashlib
from comun import *

lineas = []
for a in sorted(x for x in EV.rglob("*") if x.is_file()):
    h = hashlib.sha256(a.read_bytes()).hexdigest()
    lineas.append(f"{h}  {a.relative_to(EV).as_posix()}")
    corta = a.relative_to(EV).as_posix()
    if len(corta) > 44:
        corta = corta[:22] + "…" + corta[-21:]
    print(h[:12], corta)
acta = "\n".join(lineas) + "\n"
Path("manifiesto.txt").write_bytes(acta.encode())
print("Hash del manifiesto:",
      hashlib.sha256(acta.encode()).hexdigest()[:24])
for f in lee_json("chatgpt", "export_manifest.json")["files"]:
    real = (EV / "chatgpt" / f["path"]).stat().st_size
    print("OK " if real == f["size"] else "MAL", f["path"], real)

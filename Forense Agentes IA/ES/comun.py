import hashlib, json, pathlib

BASE = pathlib.Path("evidencia")

def lee(nombre):
    with open(BASE / nombre, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]

def canon(obj):
    return json.dumps(obj, sort_keys=True,
                      ensure_ascii=False,
                      separators=(",", ":"))

def sha(dato):
    if isinstance(dato, str):
        dato = dato.encode("utf-8")
    return hashlib.sha256(dato).hexdigest()

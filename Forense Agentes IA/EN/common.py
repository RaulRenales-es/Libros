import hashlib, json, pathlib

BASE = pathlib.Path("evidence")

def load(name):
    with open(BASE / name, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]

def canon(obj):
    return json.dumps(obj, sort_keys=True,
                      ensure_ascii=False,
                      separators=(",", ":"))

def sha(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()

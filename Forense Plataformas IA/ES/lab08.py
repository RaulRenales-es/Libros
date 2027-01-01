from comun import *

hilos = {}
for x in lee_json("gemini", "MyActivity.json"):
    hilos.setdefault(x["titleUrl"].rsplit("/", 1)[1], []).append(x)
for ident, v in hilos.items():
    v.sort(key=lambda x: x["time"])
    print(ident, "|", len(v), "intercambios")
    for x in v:
        d = {p["name"]: p["value"] for p in x["details"]}
        print("  ", hora(iso(x["time"])), d["Request"])
        print("      >", d.get("Response",
                               "RESPUESTA AUSENTE"))

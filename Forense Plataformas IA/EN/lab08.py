from common import *

threads = {}
for x in read_json("gemini", "MyActivity.json"):
    threads.setdefault(x["titleUrl"].rsplit("/", 1)[1], []).append(x)
for ident, v in threads.items():
    v.sort(key=lambda x: x["time"])
    print(ident, "|", len(v), "exchanges")
    for x in v:
        d = {p["name"]: p["value"] for p in x["details"]}
        print("  ", stamp(iso(x["time"])), d["Request"])
        print("      >", d.get("Response",
                               "RESPONSE MISSING"))

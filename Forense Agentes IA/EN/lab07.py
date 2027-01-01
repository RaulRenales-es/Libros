# Which version of the document did the agent read?
from common import BASE, load, sha

for g in load("gateway.jsonl"):
    if g["tool"] != "kb.search":
        continue
    doc, h = g["result"]["doc"], g["result"]["sha256"]
    print("Retrieved", doc, h[:16])
    for d in ("kb", "kb_backup"):
        b = (BASE / d / f"{doc}.md").read_bytes()
        s = "MATCH" if sha(b) == h else "different"
        print(f"  {d:<11}{sha(b)[:16]} {s}")
        print("   ", b.decode("utf-8").strip())

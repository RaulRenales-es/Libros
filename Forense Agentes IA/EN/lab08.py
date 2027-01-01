# Reconciling calls across three sources
from common import load

T1 = {x["call_id"]: x for x in load("transcript.jsonl")
      if x["role"] == "tool"}
T2 = {x["attributes"]["gen_ai.tool.call.id"]
      for x in load("spans.jsonl")
      if "gen_ai.tool.call.id" in x["attributes"]}
T3 = {x["call_id"]: x for x in load("gateway.jsonl")}
print((
    "id   tool              transcr. traces "
    "gateway"))
for c in sorted(set(T1) | T2 | set(T3)):
    n = (T3.get(c) or T1.get(c) or {}).get("tool", "?")
    v = ["yes" if c in t else "NO" for t in (T1, T2, T3)]
    print(f"{c:<5}{n:<18}{v[0]:<9}{v[1]:<7}{v[2]}")
    if c in T1 and c in T3:
        if T1[c]["args"] != T3[c]["args"]:
            print("     ", "ARGUMENTS DIFFER")

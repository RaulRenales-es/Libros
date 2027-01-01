# Qué se mostró, qué se aprobó y qué se ejecutó
from datetime import datetime
from comun import canon, lee, sha

H = datetime.fromisoformat
ap = {a["call_id"]: a for a in lee("approvals.jsonl")}
for g in lee("gateway.jsonl"):
    a = ap.get(g["call_id"])
    if not a:
        if g["tool"] in ("mail.send", "memory.write"):
            print(g["call_id"], g["tool"],
                  "| SIN APROBACIÓN HUMANA")
        continue
    seg = (H(a["decided_at"])
           - H(a["shown_at"])).total_seconds()
    igual = a["args_sha256"] == sha(canon(g["args"]))
    falta = [f"{k}={v}" for k, v in g["args"].items()
             if str(v) not in a["shown_text"]]
    print(g["call_id"], g["tool"], "|", a["user"], "|",
          seg, "s")
    print("   ", "mostrado:", a["shown_text"])
    print("   ", "mismos argumentos:",
          "sí" if igual else "NO")
    print("   ", "no mostrado:", falta)

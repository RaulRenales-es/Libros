# What was shown, approved and executed
from datetime import datetime
from common import canon, load, sha

H = datetime.fromisoformat
ap = {a["call_id"]: a for a in load("approvals.jsonl")}
for g in load("gateway.jsonl"):
    a = ap.get(g["call_id"])
    if not a:
        if g["tool"] in ("mail.send", "memory.write"):
            print(g["call_id"], g["tool"],
                  "| NO HUMAN APPROVAL")
        continue
    secs = (H(a["decided_at"])
           - H(a["shown_at"])).total_seconds()
    same = a["args_sha256"] == sha(canon(g["args"]))
    missing = [f"{k}={v}" for k, v in g["args"].items()
             if str(v) not in a["shown_text"]]
    print(g["call_id"], g["tool"], "|", a["user"], "|",
          secs, "s")
    print("   ", "shown:", a["shown_text"])
    print("   ", "same arguments:",
          "yes" if same else "NO")
    print("   ", "not shown:", missing)

from common import *

for c in gpt_chats():
    print(c["title"])
    for n in branch(c):
        m = n["message"]
        if not m:
            continue
        for a in m["metadata"].get("attachments", []):
            print("  ", "attached:", a["name"], a["size"])
        if m["weight"] == 0:
            kind = m["content"]["content_type"]
            print("  ", "hidden:", m["author"]["role"],
                  f"[{kind}]", text(n)[:34] or "(empty)")

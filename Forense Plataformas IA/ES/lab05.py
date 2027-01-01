from comun import *

for c in chats_gpt():
    print(c["title"])
    for n in rama(c):
        m = n["message"]
        if not m:
            continue
        for a in m["metadata"].get("attachments", []):
            print("  ", "adjunto:", a["name"], a["size"])
        if m["weight"] == 0:
            tipo = m["content"]["content_type"]
            print("  ", "oculto:", m["author"]["role"],
                  f"[{tipo}]", texto(n)[:34] or "(vacío)")

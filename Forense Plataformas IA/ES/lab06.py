from comun import *

aud = lee_csv("claude", "auditoria.csv")
chats = {c["id"]: c for c in lee_json("claude", "chats.json")["data"]}
con_texto = {c["uuid"] for c in lee_json("claude", "conversations.json")}
for i, c in chats.items():
    print(i[:20] + "…", "|", c["name"] or "(sin título)")
    print("  ", "contenido:",
          "sí" if i in con_texto else "NO",
          "|", "borrado:", c["deleted_at"] or "-")
    for e in (x for x in aud if x["entity_info"] == i):
        print("  ", hora(iso(e["created_at"])), f"{e['event']:<22}",
              e["actor_info"].split("@")[0], e["ip_address"])

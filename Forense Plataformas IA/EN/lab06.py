from common import *

aud = read_csv("claude", "audit.csv")
chats = {c["id"]: c for c in read_json("claude", "chats.json")["data"]}
with_text = {c["uuid"] for c in read_json("claude", "conversations.json")}
for i, c in chats.items():
    print(i[:20] + "…", "|", c["name"] or "(no title)")
    print("  ", "content:",
          "yes" if i in with_text else "NO",
          "|", "deleted:", c["deleted_at"] or "-")
    for e in (x for x in aud if x["entity_info"] == i):
        print("  ", stamp(iso(e["created_at"])), f"{e['event']:<22}",
              e["actor_info"].split("@")[0], e["ip_address"])

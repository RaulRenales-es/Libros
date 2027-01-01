from common import *

CL = []


def put(d, source, what):
    CL.append((d, source, what))


for c in gpt_chats():
    for n in c["mapping"].values():
        m = n["message"]
        if m and m["weight"] and m["author"]["role"] == "user":
            put(epoch(m["create_time"]), "ChatGPT", text(n))
for x in read_csv("provider",
                 "sessions.csv"):
    if x["event"] != "message":
        put(iso(x["time_utc"]), "session",
            f"{x['event']} {x['session']} {x['ip']}")
for x in read_csv("claude", "audit.csv"):
    put(iso(x["created_at"]), "Claude",
        f"{x['actor_info'].split('@')[0]} {x['event']} {x['ip_address']}")
for x in read_jsonl("copilot", "audit.jsonl"):
    r = x["CopilotEventData"]["AccessedResources"]
    put(iso(x["CreationTime"]), "Copilot", x["UserId"].split("@")[0]
        + " " + (r[0]["Status"] + " " + r[0]["Name"] if r else "-"))
for x in read_json("gemini", "MyActivity.json"):
    put(iso(x["time"]), "Gemini", x["details"][0]["value"])
for eq in ("OF12", "CO07"):
    for us, title in sql("browser/" + f"ALM-{eq}_History",
                       "SELECT visit_time, title FROM visits v "
                       "JOIN urls u ON u.id = v.url"):
        put(webkit(us), eq, title)
for s, fr in sql("phone/" + "deepseek_chat_7310.db",
                 "SELECT inserted_at, fragments FROM "
                 "chat_session_messages_d02 WHERE role='USER'"):
    put(epoch(s), "DeepSeek", json.loads(fr)[0]["content"])
start, end = iso("2026-11-18T20:00:00"), iso("2026-11-19T07:00:00")
for d, f, q in sorted(CL):
    if start <= d <= end:
        print(f"{stamp(d)} {f:<9}{q[:46]}")
print(len(CL), "events in all")

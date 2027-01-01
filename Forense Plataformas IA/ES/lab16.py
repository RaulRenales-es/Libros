from comun import *

CL = []


def pon(d, fuente, que):
    CL.append((d, fuente, que))


for c in chats_gpt():
    for n in c["mapping"].values():
        m = n["message"]
        if m and m["weight"] and m["author"]["role"] == "user":
            pon(epoch(m["create_time"]), "ChatGPT", texto(n))
for x in lee_csv("proveedor",
                 "sesiones.csv"):
    if x["event"] != "message":
        pon(iso(x["time_utc"]), "sesión",
            f"{x['event']} {x['session']} {x['ip']}")
for x in lee_csv("claude", "auditoria.csv"):
    pon(iso(x["created_at"]), "Claude",
        f"{x['actor_info'].split('@')[0]} {x['event']} {x['ip_address']}")
for x in lee_jsonl("copilot", "auditoria.jsonl"):
    r = x["CopilotEventData"]["AccessedResources"]
    pon(iso(x["CreationTime"]), "Copilot", x["UserId"].split("@")[0]
        + " " + (r[0]["Status"] + " " + r[0]["Name"] if r else "-"))
for x in lee_json("gemini", "MyActivity.json"):
    pon(iso(x["time"]), "Gemini", x["details"][0]["value"])
for eq in ("OF12", "CO07"):
    for us, tit in sql("navegador/" + f"ALM-{eq}_History",
                       "SELECT visit_time, title FROM visits v "
                       "JOIN urls u ON u.id = v.url"):
        pon(webkit(us), eq, tit)
for s, fr in sql("movil/" + "deepseek_chat_7310.db",
                 "SELECT inserted_at, fragments FROM "
                 "chat_session_messages_d02 WHERE role='USER'"):
    pon(epoch(s), "DeepSeek", json.loads(fr)[0]["content"])
ini, fin = iso("2026-11-18T20:00:00"), iso("2026-11-19T07:00:00")
for d, f, q in sorted(CL):
    if ini <= d <= fin:
        print(f"{hora(d)} {f:<9}{q[:46]}")
print(len(CL), "sucesos en total")

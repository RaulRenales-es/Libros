from comun import *


def linea(nombre, horas):
    v = sorted(horas)
    print(f"{nombre:<20}{len(v):>3}  {hora(v[0])}  {hora(v[-1])}")


print("Fuente                n  primero         último")
linea("ChatGPT", [epoch(n["message"]["create_time"])
                  for c in chats_gpt() for n in c["mapping"].values()
                  if n["message"] and n["message"]["create_time"]])
linea("Claude, auditoría",
      [iso(x["created_at"]) for x in
       lee_csv("claude", "auditoria.csv")])
linea("Claude, mensajes",
      [iso(m["created_at"])
       for c in lee_json("claude", "conversations.json")
       for m in c["chat_messages"]])
cop = lee_jsonl("copilot", "auditoria.jsonl")
linea("Copilot, auditoría",
      [iso(x["CreationTime"]) for x in cop])
linea("Gemini", [iso(x["time"]) for x in
                 lee_json("gemini", "MyActivity.json")])
for eq in ("ALM-OF12", "ALM-CO07"):
    ruta = "navegador/" + eq + "_History"
    linea(eq, [webkit(x[0]) for x in
               sql(ruta, "SELECT visit_time FROM visits")])

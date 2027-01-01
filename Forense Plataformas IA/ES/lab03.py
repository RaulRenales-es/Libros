from comun import *

MADRID = timezone(timedelta(hours=1))      # solo en horario de invierno
gpt = next(n["message"]["create_time"] for c in chats_gpt()
           for n in c["mapping"].values() if "Gres" in texto(n))
nav = sql("navegador/ALM-CO07_History",
          "SELECT max(visit_time) FROM visits")[0][0]
ds = sql("movil/" + "deepseek_chat_7310.db",
         "SELECT min(inserted_at) FROM chat_session_messages_d02")[0][0]
cop = lee_jsonl("copilot", "auditoria.jsonl")[1]
gem = lee_json("gemini", "MyActivity.json")[-1]["time"]
cla = lee_csv("claude", "auditoria.csv")[0]["created_at"]
for fuente, crudo, leer in [
        ("ChatGPT", gpt, epoch), ("DeepSeek", ds, epoch),
        ("Chromium", nav, webkit), ("Claude", cla, iso),
        ("Gemini", gem, iso), ("Copilot", cop["CreationTime"], iso)]:
    d = leer(crudo)
    print(f"{fuente:<9}{str(crudo):<21}{hora(d)} UTC  "
          f"{d.astimezone(MADRID):%H:%M:%S} Madrid")

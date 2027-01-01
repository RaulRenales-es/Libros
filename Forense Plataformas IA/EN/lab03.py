from common import *

MADRID = timezone(timedelta(hours=1))      # winter time only
gpt = next(n["message"]["create_time"] for c in gpt_chats()
           for n in c["mapping"].values() if "Gres" in text(n))
nav = sql("browser/ALM-CO07_History",
          "SELECT max(visit_time) FROM visits")[0][0]
ds = sql("phone/" + "deepseek_chat_7310.db",
         "SELECT min(inserted_at) FROM chat_session_messages_d02")[0][0]
cop = read_jsonl("copilot", "audit.jsonl")[1]
gem = read_json("gemini", "MyActivity.json")[-1]["time"]
cla = read_csv("claude", "audit.csv")[0]["created_at"]
for source, raw, parse in [
        ("ChatGPT", gpt, epoch), ("DeepSeek", ds, epoch),
        ("Chromium", nav, webkit), ("Claude", cla, iso),
        ("Gemini", gem, iso), ("Copilot", cop["CreationTime"], iso)]:
    d = parse(raw)
    print(f"{source:<9}{str(raw):<21}{stamp(d)} UTC  "
          f"{d.astimezone(MADRID):%H:%M:%S} Madrid")

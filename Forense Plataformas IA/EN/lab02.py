from common import *


def row(name, times):
    v = sorted(times)
    print(f"{name:<20}{len(v):>3}  {stamp(v[0])}  {stamp(v[-1])}")


print("Source                n  first           last")
row("ChatGPT", [epoch(n["message"]["create_time"])
                  for c in gpt_chats() for n in c["mapping"].values()
                  if n["message"] and n["message"]["create_time"]])
row("Claude, audit",
      [iso(x["created_at"]) for x in
       read_csv("claude", "audit.csv")])
row("Claude, messages",
      [iso(m["created_at"])
       for c in read_json("claude", "conversations.json")
       for m in c["chat_messages"]])
cop = read_jsonl("copilot", "audit.jsonl")
row("Copilot, audit",
      [iso(x["CreationTime"]) for x in cop])
row("Gemini", [iso(x["time"]) for x in
                 read_json("gemini", "MyActivity.json")])
for eq in ("ALM-OF12", "ALM-CO07"):
    path = "browser/" + eq + "_History"
    row(eq, [webkit(x[0]) for x in
               sql(path, "SELECT visit_time FROM visits")])

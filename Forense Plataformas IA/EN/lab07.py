from common import *

txt = {f["message_id"]: f["text"] for f in
       read_csv("copilot", "ediscovery.csv")}
for r in read_jsonl("copilot", "audit.jsonl"):
    d = r["CopilotEventData"]
    print(stamp(iso(r["CreationTime"])), r["UserId"].split("@")[0],
          d["AppHost"])
    for a in d["AccessedResources"]:
        print("  ", a["Action"], a["Status"], a["Name"])
    for m in d["Messages"]:
        who = "prompt:   " if m["isPrompt"] \
            else "response: "
        print("  ", who, txt.get(m["Id"], "NO TEXT"))

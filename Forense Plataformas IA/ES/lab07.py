from comun import *

txt = {f["message_id"]: f["text"] for f in
       lee_csv("copilot", "ediscovery.csv")}
for r in lee_jsonl("copilot", "auditoria.jsonl"):
    d = r["CopilotEventData"]
    print(hora(iso(r["CreationTime"])), r["UserId"].split("@")[0],
          d["AppHost"])
    for a in d["AccessedResources"]:
        print("  ", a["Action"], a["Status"], a["Name"])
    for m in d["Messages"]:
        quien = "pregunta: " if m["isPrompt"] \
            else "respuesta:"
        print("  ", quien, txt.get(m["Id"], "SIN TEXTO"))

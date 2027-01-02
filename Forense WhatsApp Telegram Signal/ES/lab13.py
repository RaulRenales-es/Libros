from comun import *

m = lee_json("bruno", "telegram", "result.json")["messages"]
ids = {x["id"] for x in m}
for x in m:
    print(x["id"], hora(seg(x["date_unixtime"])), x["from"].split()[0],
          "|", x["text"])
    if "edited_unixtime" in x:
        print("      <-", "editado",
              hora(seg(x["edited_unixtime"])))
    r = x.get("reply_to_message_id")
    if r and r not in ids:
        print("      <-", "responde al", r,
              "que no está")
print("Números entre el primero y el último:", max(ids) - min(ids) + 1,
      "|", "mensajes:", len(ids))

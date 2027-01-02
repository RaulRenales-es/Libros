from common import *

m = read_json("bruno", "telegram", "result.json")["messages"]
ids = {x["id"] for x in m}
for x in m:
    print(x["id"], stamp(secs(x["date_unixtime"])), x["from"].split()[0],
          "|", x["text"])
    if "edited_unixtime" in x:
        print("      <-", "edited",
              stamp(secs(x["edited_unixtime"])))
    r = x.get("reply_to_message_id")
    if r and r not in ids:
        print("      <-", "replies to", r,
              "which is missing")
print("Numbers between first and last:", max(ids) - min(ids) + 1,
      "|", "messages:", len(ids))

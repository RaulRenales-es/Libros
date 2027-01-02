import hashlib
from common import *

record = read_csv("custody.csv")
copied = next(x["received_utc"] for x in record if x["supplied_by"] == "bruno")
copied = datetime.fromisoformat(copied.replace("Z", "+00:00"))
filed = (EV / "ivan" / "screenshot.png").read_bytes()
for tp, txt, n, lasts, start, erased, js in sql(SIGNAL, """
        SELECT type, body, sent_at, expireTimer,
               expirationStartTimestamp, isErased, json
        FROM messages ORDER BY sent_at"""):
    end = ms(start + lasts * 1000)
    print(stamp(ms(n)), tp, "|", "[deleted for everyone]"
          if erased else txt)
    print("   ", "due to expire", stamp(end), "|",
          "copied", stamp(copied),
          "<- still there" if copied > end else "")
    for a in json.loads(js)["attachments"]:
        f = (SIGNAL.parent / "attachments.noindex" / a["path"])
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        print("   ", a["fileName"], a["size"], h[:16])
        print("   ", "Is it the screenshot filed in court?",
              h == hashlib.sha256(filed).hexdigest())

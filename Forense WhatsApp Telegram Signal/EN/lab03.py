from common import *

n = sql(NURIA, "SELECT timestamp FROM message WHERE _id=5110")[0][0]
i = sql(IVAN, "SELECT ZMESSAGEDATE FROM ZWAMESSAGE WHERE ZTEXT LIKE "
        + "'If you pay%'")[0][0]
m = read_json("bruno", "telegram", "result.json")["messages"][2]
s = sql(SIGNAL, "SELECT sent_at FROM messages")[0][0]
print("Android ", n, "->", stamp(ms(n)))
print("iPhone  ", round(i, 3), "->", stamp(apple(i)))
print("Telegram", m["date_unixtime"], "->", stamp(secs(m["date_unixtime"])),
      "|", m["date"])
print("Signal  ", s, "->", stamp(ms(s)))
print("If you read the iPhone value as Unix:", secs(i).date())

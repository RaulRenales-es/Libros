from comun import *

n = sql(NURIA, "SELECT timestamp FROM message WHERE _id=5110")[0][0]
i = sql(IVAN, "SELECT ZMESSAGEDATE FROM ZWAMESSAGE WHERE ZTEXT LIKE "
        + "'Si pagas%'")[0][0]
m = lee_json("bruno", "telegram", "result.json")["messages"][2]
s = sql(SIGNAL, "SELECT sent_at FROM messages")[0][0]
print("Android ", n, "->", hora(ms(n)))
print("iPhone  ", round(i, 3), "->", hora(apple(i)))
print("Telegram", m["date_unixtime"], "->", hora(seg(m["date_unixtime"])),
      "|", m["date"])
print("Signal  ", s, "->", hora(ms(s)))
print("Si leyeras el iPhone como Unix:", seg(i).date())

from comun import *


def cubre(nombre, horas):
    print(f"{nombre:<26}{len(horas):>3}  {hora(min(horas))}  "
          f"{hora(max(horas))}")


Q = "SELECT timestamp FROM message"
cubre("Nuria, sin -wal",
      [ms(x) for x, in sql(NURIA, Q)])
cubre("Nuria, con -wal",
      [ms(x) for x, in sql_wal(NURIA, Q)])
cubre("Iván, copia de iPhone",
      [apple(x) for x, in sql(IVAN, "SELECT ZMESSAGEDATE "
                              "FROM ZWAMESSAGE")])
m = lee_json("bruno", "telegram", "result.json")["messages"]
cubre("Bruno, Telegram",
      [seg(x["date_unixtime"]) for x in m])
cubre("Bruno, Signal",
      [ms(x) for x, in sql(SIGNAL, "SELECT sent_at FROM messages")])

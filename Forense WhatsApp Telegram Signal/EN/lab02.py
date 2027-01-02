from common import *


def covers(name, times):
    print(f"{name:<26}{len(times):>3}  {stamp(min(times))}  "
          f"{stamp(max(times))}")


Q = "SELECT timestamp FROM message"
covers("Nuria, without -wal",
      [ms(x) for x, in sql(NURIA, Q)])
covers("Nuria, with -wal",
      [ms(x) for x, in sql_wal(NURIA, Q)])
covers("Iván, iPhone copy",
      [apple(x) for x, in sql(IVAN, "SELECT ZMESSAGEDATE "
                              "FROM ZWAMESSAGE")])
m = read_json("bruno", "telegram", "result.json")["messages"]
covers("Bruno, Telegram",
      [secs(x["date_unixtime"]) for x in m])
covers("Bruno, Signal",
      [ms(x) for x, in sql(SIGNAL, "SELECT sent_at FROM messages")])

from common import *

top = sql(IVAN, "SELECT Z_MAX FROM Z_PRIMARYKEY "
           "WHERE Z_NAME='WAMessage'")[0][0]
rows = sql(IVAN, """SELECT Z_PK, ZSORT, ZMESSAGEDATE, ZISFROMME,
        ZSTANZAID, ZTEXT FROM ZWAMESSAGE WHERE ZCHATSESSION = 1
        ORDER BY ZMESSAGEDATE""")
print("Table counter:", top)
prev = 0
for pk, order, f, mine, key, txt in rows:
    doubts = []
    if pk > top:
        doubts.append("above the counter")
    if pk < prev:
        doubts.append("previous one is later")
    if sum(x[1] == order for x in rows) > 1:
        doubts.append("repeated order")
    if f == int(f):
        doubts.append("exact seconds")
    if not mine and client(key) == "iOS":
        doubts.append("iOS client")
    prev = pk
    print(pk, int(order), stamp(apple(f)), client(key),
          (txt or "[audio]")[:24])
    if doubts:
        print("    <-", "; ".join(doubts))

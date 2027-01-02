from comun import *

CL = []


def pon(d, fuente, que):
    CL.append((d, fuente, que))


for i, yo, n, x in sql_wal(NURIA, "SELECT _id, from_me, timestamp, "
                           "text_data FROM message"):
    pon(ms(n), "Android", f"{i} {'>' if yo else '<'} "
        + (x or "[eliminado para todos]"))
pon(ms(sql(NURIA, "SELECT edited_timestamp FROM message_edit_info")
       [0][0]), "Android", "5110 editado")
for i, n in sql(Path("copia_descifrada.db"),
                "SELECT _id, timestamp FROM message WHERE _id=5107"):
    pon(ms(n), "Copia", f"{i} > " + "nota de voz")
for pk, n, x in sql(IVAN, "SELECT Z_PK, ZMESSAGEDATE, ZTEXT FROM "
                    "ZWAMESSAGE WHERE Z_PK > (SELECT Z_MAX FROM "
                    "Z_PRIMARYKEY)"):
    pon(apple(n), "iPhone ?", f"{pk} {x}")
for x in lee_json("bruno", "telegram", "result.json")["messages"]:
    pon(seg(x["date_unixtime"]), "Telegram",
        x["from"].split()[0] + ": " + x["text"])
    if "edited_unixtime" in x:
        pon(seg(x["edited_unixtime"]), "Telegram",
            f"{x['id']} " + "editado")
for tp, n, x, b in sql(SIGNAL, "SELECT type, sent_at, body, isErased "
                       "FROM messages"):
    pon(ms(n), "Signal", ("< " if tp == "incoming" else "> ")
        + ("[eliminado]" if b else x))
pon(datetime(2026, 11, 16, 20, 47, 3, tzinfo=UTC), "PNG ?",
    "fecha interna de la captura")
ini = datetime(2026, 11, 10, tzinfo=UTC)
for d, f, q in sorted(CL):
    if d >= ini:
        print(f"{hora(d)} {f:<9}{q[:46]}")
print(len(CL), "sucesos en total")

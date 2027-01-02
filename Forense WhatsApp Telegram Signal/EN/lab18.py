from common import *

CL = []


def put(d, source, what):
    CL.append((d, source, what))


for i, mine, n, x in sql_wal(NURIA, "SELECT _id, from_me, timestamp, "
                           "text_data FROM message"):
    put(ms(n), "Android", f"{i} {'>' if mine else '<'} "
        + (x or "[deleted for everyone]"))
put(ms(sql(NURIA, "SELECT edited_timestamp FROM message_edit_info")
       [0][0]), "Android", "5110 edited")
for i, n in sql(Path("decrypted_backup.db"),
                "SELECT _id, timestamp FROM message WHERE _id=5107"):
    put(ms(n), "Backup", f"{i} > " + "voice note")
for pk, n, x in sql(IVAN, "SELECT Z_PK, ZMESSAGEDATE, ZTEXT FROM "
                    "ZWAMESSAGE WHERE Z_PK > (SELECT Z_MAX FROM "
                    "Z_PRIMARYKEY)"):
    put(apple(n), "iPhone ?", f"{pk} {x}")
for x in read_json("bruno", "telegram", "result.json")["messages"]:
    put(secs(x["date_unixtime"]), "Telegram",
        x["from"].split()[0] + ": " + x["text"])
    if "edited_unixtime" in x:
        put(secs(x["edited_unixtime"]), "Telegram",
            f"{x['id']} " + "edited")
for tp, n, x, b in sql(SIGNAL, "SELECT type, sent_at, body, isErased "
                       "FROM messages"):
    put(ms(n), "Signal", ("< " if tp == "incoming" else "> ")
        + ("[deleted]" if b else x))
put(datetime(2026, 11, 16, 20, 47, 3, tzinfo=UTC), "PNG ?",
    "internal date of the screenshot")
start = datetime(2026, 11, 10, tzinfo=UTC)
for d, f, q in sorted(CL):
    if d >= start:
        print(f"{stamp(d)} {f:<9}{q[:46]}")
print(len(CL), "events in all")

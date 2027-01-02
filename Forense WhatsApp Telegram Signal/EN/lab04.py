from common import *

contacts = dict(sql(EV / "nuria" / "wa.db",
                  "SELECT jid, display_name FROM wa_contacts"))
print("Nuria:")
for lid, tel in sql(NURIA, """SELECT l.raw_string, p.raw_string
        FROM jid_map m JOIN jid l ON l._id = m.lid_row_id
        JOIN jid p ON p._id = m.jid_row_id"""):
    print("  ", lid, "=", tel.split("@")[0], "=", contacts.get(tel))
print("Iván:")
for j, n in sql(IVAN, "SELECT ZCONTACTJID, ZPARTNERNAME "
                "FROM ZWACHATSESSION"):
    print("  ", j.split("@")[0], "=", n)
print("Telegram:")
for pair in sorted({(x["from_id"], x["from"]) for x in
                   read_json("bruno", "telegram", "result.json")
                   ["messages"]}):
    print("  ", *pair)
print("Signal:")
for s, tel, n in sql(SIGNAL, "SELECT serviceId, e164, name "
                     "FROM conversations"):
    print("  ", "…" + s[-12:], tel, n)

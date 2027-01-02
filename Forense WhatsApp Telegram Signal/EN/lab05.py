from common import *

KIND = {0: "", 2: "[audio]",
        15: "[deleted for everyone]"}
for i, ch, mine, d, tp, txt, q in sql_wal(NURIA, """
        SELECT m._id, c.subject, m.from_me, m.timestamp, m.message_type,
               m.text_data, COALESCE(p.user, j.user)
        FROM message m JOIN chat c ON c._id = m.chat_row_id
        LEFT JOIN jid j ON j._id = m.sender_jid_row_id
        LEFT JOIN jid_map k ON k.lid_row_id = j._id
        LEFT JOIN jid p ON p._id = k.jid_row_id ORDER BY m._id"""):
    who = "Nuria" if mine else {
        "2": "Iván", "3": "Bruno", "4": "Elsa"}[q[-1]]
    print(i, stamp(ms(d)), "group" if ch else "  -  ",
          f"{who:<6}", KIND[tp] or txt[:38])

from comun import *

TIPO = {0: "", 2: "[audio]",
        15: "[eliminado para todos]"}
for i, ch, yo, d, tp, txt, q in sql_wal(NURIA, """
        SELECT m._id, c.subject, m.from_me, m.timestamp, m.message_type,
               m.text_data, COALESCE(p.user, j.user)
        FROM message m JOIN chat c ON c._id = m.chat_row_id
        LEFT JOIN jid j ON j._id = m.sender_jid_row_id
        LEFT JOIN jid_map k ON k.lid_row_id = j._id
        LEFT JOIN jid p ON p._id = k.jid_row_id ORDER BY m._id"""):
    quien = "Nuria" if yo else {
        "2": "Iván", "3": "Bruno", "4": "Elsa"}[q[-1]]
    print(i, hora(ms(d)), "grupo" if ch else "  -  ",
          f"{quien:<6}", TIPO[tp] or txt[:38])

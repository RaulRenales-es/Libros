from comun import *

for i, n, r, l, p in sql_wal(NURIA, """
        SELECT m._id, m.timestamp, r.receipt_timestamp,
               r.read_timestamp, r.played_timestamp
        FROM receipt_user r JOIN message m ON m._id = r.message_row_id
        ORDER BY m._id"""):
    print(i, "enviado", hora(ms(n)), "|",
          "entregado", hora(ms(r))[6:], "|",
          "leído", hora(ms(l))[6:],
          f"(+{(l - n) // 1000} s)")

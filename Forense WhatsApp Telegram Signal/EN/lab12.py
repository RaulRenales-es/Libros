from common import *

a = {k: (i, mine, ms(n), x) for i, mine, n, k, x in sql_wal(
    NURIA, "SELECT _id, from_me, timestamp, key_id, text_data "
    "FROM message")}
a.update({k: (i, mine, ms(n), x) for i, mine, n, k, x in sql(
    Path("decrypted_backup.db"),
    "SELECT _id, from_me, timestamp, key_id, text_data "
    "FROM message WHERE _id = 5107")})
b = {k: (i, mine, apple(n), x) for i, mine, n, k, x in sql(
    IVAN, "SELECT Z_PK, ZISFROMME, ZMESSAGEDATE, ZSTANZAID, ZTEXT "
    "FROM ZWAMESSAGE")}
common_ids = a.keys() & b.keys()
print("On both ends:", len(common_ids))
print("Same text:",
      sum(a[k][3] == b[k][3] for k in common_ids))
print("Largest time difference:",
      round(max(abs((a[k][2] - b[k][2]).total_seconds())
                for k in common_ids), 2), "s")
for k in b.keys() - a.keys():
    print("Only in Iván's copy:",
          b[k][0], stamp(b[k][2]), b[k][3])
for k in a.keys() - b.keys():
    print("Only in Nuria's:", a[k][0])
print("Clients used by Nuria's account:")
for k, (i, mine, d, x) in sorted(a.items(), key=lambda z: z[1][0]):
    if mine:
        print("  ", i, stamp(d), client(k))
for osname, kind, place, start in sql(
        EV / "nuria" / "companion_devices.db", "SELECT device_os, "
        "platform_type, place_name, login_time FROM devices"):
    print("Linked device:", osname, kind, place,
          stamp(ms(start)))

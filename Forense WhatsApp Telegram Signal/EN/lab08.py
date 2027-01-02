from common import *

schema = sql(NURIA, "SELECT sql FROM sqlite_master "
              "WHERE name='message'")[0][0]
print("AUTOINCREMENT:", "AUTOINCREMENT" in schema,
      "| sqlite_sequence:", sql_wal(NURIA, "SELECT seq FROM "
      "sqlite_sequence WHERE name='message'")[0][0])
rows = sql_wal(NURIA, "SELECT _id, timestamp FROM message "
                "ORDER BY _id")
for (a, da), (b, db) in zip(rows, rows[1:]):
    if b - a > 1:
        print("Missing", *range(a + 1, b), "|",
              "between", stamp(ms(da)), "and",
              stamp(ms(db)))
fake = datetime(2026, 11, 12, 18, 45, 12, tzinfo=UTC)
a = max(x for x in rows if ms(x[1]) < fake)
b = min(x for x in rows if ms(x[1]) > fake)
print("The disputed message would fall between", a[0], "and", b[0])
print("Gaps there:", b[0] - a[0] - 1)

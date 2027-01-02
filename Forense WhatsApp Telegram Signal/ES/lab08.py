from comun import *

esquema = sql(NURIA, "SELECT sql FROM sqlite_master "
              "WHERE name='message'")[0][0]
print("AUTOINCREMENT:", "AUTOINCREMENT" in esquema,
      "| sqlite_sequence:", sql_wal(NURIA, "SELECT seq FROM "
      "sqlite_sequence WHERE name='message'")[0][0])
filas = sql_wal(NURIA, "SELECT _id, timestamp FROM message "
                "ORDER BY _id")
for (a, da), (b, db) in zip(filas, filas[1:]):
    if b - a > 1:
        print("Falta", *range(a + 1, b), "|",
              "entre", hora(ms(da)), "y",
              hora(ms(db)))
falso = datetime(2026, 11, 12, 18, 45, 12, tzinfo=UTC)
a = max(x for x in filas if ms(x[1]) < falso)
b = min(x for x in filas if ms(x[1]) > falso)
print("El mensaje discutido caería entre", a[0], "y", b[0])
print("Huecos ahí:", b[0] - a[0] - 1)

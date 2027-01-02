from comun import *

a = {k: (i, yo, ms(n), x) for i, yo, n, k, x in sql_wal(
    NURIA, "SELECT _id, from_me, timestamp, key_id, text_data "
    "FROM message")}
a.update({k: (i, yo, ms(n), x) for i, yo, n, k, x in sql(
    Path("copia_descifrada.db"),
    "SELECT _id, from_me, timestamp, key_id, text_data "
    "FROM message WHERE _id = 5107")})
b = {k: (i, yo, apple(n), x) for i, yo, n, k, x in sql(
    IVAN, "SELECT Z_PK, ZISFROMME, ZMESSAGEDATE, ZSTANZAID, ZTEXT "
    "FROM ZWAMESSAGE")}
comunes = a.keys() & b.keys()
print("En los dos lados:", len(comunes))
print("Mismo texto:",
      sum(a[k][3] == b[k][3] for k in comunes))
print("Diferencia máxima de hora:",
      round(max(abs((a[k][2] - b[k][2]).total_seconds())
                for k in comunes), 2), "s")
for k in b.keys() - a.keys():
    print("Solo en la copia de Iván:",
          b[k][0], hora(b[k][2]), b[k][3])
for k in a.keys() - b.keys():
    print("Solo en Nuria:", a[k][0])
print("Clientes que usó la cuenta de Nuria:")
for k, (i, yo, d, x) in sorted(a.items(), key=lambda z: z[1][0]):
    if yo:
        print("  ", i, hora(d), origen(k))
for so, tipo, sitio, ini in sql(
        EV / "nuria" / "companion_devices.db", "SELECT device_os, "
        "platform_type, place_name, login_time FROM devices"):
    print("Dispositivo vinculado:", so, tipo, sitio,
          hora(ms(ini)))

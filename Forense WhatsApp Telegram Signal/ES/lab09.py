import hashlib, hmac, zlib
from comun import *
from aesgcm import descifra

copia = EV / "nuria" / "copia"
d = (copia / "msgstore.db.crypt15").read_bytes()
cuerpo, suma = d[:-16], d[-16:]
print("MD5:", hashlib.md5(cuerpo).digest() == suma)
# Byte 0: tamaño de la cabecera. Byte 1: marca. Después, protobuf
cab, resto = d[2:2 + d[0]], cuerpo[2 + d[0]:]
p = cab.index(b"\x1a\x12\x0a\x10") + 4
iv = cab[p:p + 16]
raiz = bytes.fromhex((copia / "clave.txt").read_text())
k = hmac.new(bytes(32), raiz, "sha256").digest()
k = hmac.new(k, b"backup encryption\x01", "sha256").digest()
claro = zlib.decompress(descifra(k, iv, resto[:-16], resto[-16:]))
print("Descifrado:", claro[:15].decode(), len(claro))
sal = Path("copia_descifrada.db")
sal.write_bytes(claro)

ahora = {i for i, in sql_wal(NURIA, "SELECT _id FROM message")}
filas = sql(sal, """SELECT m._id, m.from_me, m.timestamp, m.key_id,
        a.file_path, a.media_duration, a.file_hash, r.played_timestamp
    FROM message m LEFT JOIN message_media a ON a.message_row_id = m._id
    LEFT JOIN receipt_user r ON r.message_row_id = m._id""")
print(len(filas), "mensajes, el último del",
      hora(ms(filas[-1][2])))
for i, yo, n, clave, f, s, h, oido in filas:
    if i not in ahora:
        print("Ya no está en el teléfono:",
              i, hora(ms(n)),
              "enviado" if yo else "recibido")
        print("  ", f.split("/")[-1], s, "s", origen(clave))
        print("   SHA-256 base64:", h)
        print("  ", "Reproducido:", hora(ms(oido)))

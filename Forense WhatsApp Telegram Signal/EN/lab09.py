import hashlib, hmac, zlib
from common import *
from aesgcm import decrypt

backup = EV / "nuria" / "backup"
d = (backup / "msgstore.db.crypt15").read_bytes()
body, md5sum = d[:-16], d[-16:]
print("MD5:", hashlib.md5(body).digest() == md5sum)
# Byte 0: header size. Byte 1: flag. Then, protobuf
head, rest = d[2:2 + d[0]], body[2 + d[0]:]
p = head.index(b"\x1a\x12\x0a\x10") + 4
iv = head[p:p + 16]
root = bytes.fromhex((backup / "key.txt").read_text())
k = hmac.new(bytes(32), root, "sha256").digest()
k = hmac.new(k, b"backup encryption\x01", "sha256").digest()
plain = zlib.decompress(decrypt(k, iv, rest[:-16], rest[-16:]))
print("Decrypted:", plain[:15].decode(), len(plain))
out = Path("decrypted_backup.db")
out.write_bytes(plain)

now = {i for i, in sql_wal(NURIA, "SELECT _id FROM message")}
rows = sql(out, """SELECT m._id, m.from_me, m.timestamp, m.key_id,
        a.file_path, a.media_duration, a.file_hash, r.played_timestamp
    FROM message m LEFT JOIN message_media a ON a.message_row_id = m._id
    LEFT JOIN receipt_user r ON r.message_row_id = m._id""")
print(len(rows), "messages, the last from",
      stamp(ms(rows[-1][2])))
for i, mine, n, key, f, s, h, played in rows:
    if i not in now:
        print("No longer on the phone:",
              i, stamp(ms(n)),
              "sent" if mine else "received")
        print("  ", f.split("/")[-1], s, "s", client(key))
        print("   SHA-256 base64:", h)
        print("  ", "Played:", stamp(ms(played)))

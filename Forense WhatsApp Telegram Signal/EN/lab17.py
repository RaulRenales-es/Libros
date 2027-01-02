import base64, hashlib, struct
from common import *

f = (EV / "ivan" / "voice_note.opus").read_bytes()
p = pages = gran = 0
while p < len(f):
    assert f[p:p + 4] == b"OggS"
    gran, n = struct.unpack("<q", f[p + 6:p + 14])[0], f[p + 26]
    body = p + 27 + n
    length = sum(f[p + 27:body])
    if f[body:body + 8] == b"OpusTags":
        m = struct.unpack("<I", f[body + 8:body + 12])[0]
        print("Declared encoder:",
              f[body + 12:body + 12 + m].decode())
    p, pages = body + length, pages + 1
# Opus always counts at 48,000 samples per second
print(pages, "pages,", gran / 48000, "s,", len(f),
      "bytes")
h = base64.b64encode(hashlib.sha256(f).digest()).decode()
print("SHA-256:", h)
i, key, n, hb = sql(
    Path("decrypted_backup.db"), """
    SELECT m._id, m.key_id, m.timestamp, a.file_hash FROM message m
    JOIN message_media a ON a.message_row_id = m._id""")[0]
print("Same hash in Nuria's backup:", h == hb, "|", i, stamp(ms(n)))
other = sql(IVAN, f"SELECT Z_PK, ZISFROMME FROM ZWAMESSAGE "
           f"WHERE ZSTANZAID = '{key}'")[0]
print("Same identifier in Iván's copy:", other[0],
      "received" if not other[1] else "")

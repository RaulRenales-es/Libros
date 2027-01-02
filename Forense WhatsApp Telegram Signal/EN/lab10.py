import struct
from common import *

db = bytearray(NURIA.read_bytes())
wal = NURIA.with_name("msgstore.db-wal").read_bytes()
size, salt1 = struct.unpack(">I", wal[8:12])[0], wal[16:24]
# Classic journal mode: the copy opens without its -wal
db[18:20] = b"\x01\x01"
before, k = {}, 0
with tempfile.TemporaryDirectory() as tmp:
    for p in range(32, len(wal), 24 + size):
        page_no, end = struct.unpack(">II", wal[p:p + 8])
        if wal[p + 8:p + 16] != salt1:
            break
        data = bytearray(wal[p + 24:p + 24 + size])
        if page_no == 1:
            data[18:20] = b"\x01\x01"
        start = (page_no - 1) * size
        db[start:start + size] = data
        if not end:
            continue
        # end > 0: a transaction ends here
        k += 1
        f = Path(tmp) / f"{k}.db"
        f.write_bytes(db)
        rows = {i: (t, x) for i, t, x in sql(
            f, "SELECT _id, message_type, text_data FROM message "
            "WHERE _id > 5111")}
        for i, v in rows.items():
            if before.get(i) != v:
                print("Commit", k, "|", i,
                      "type", v[0], v[1])
        before = rows
for x in (EV / "elsa" / "exported_group.txt"
          ).read_text("utf-8").splitlines()[-2:]:
    print("Elsa:", x)

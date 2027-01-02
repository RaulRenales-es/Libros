# Builds the Azogue file. WARNING: contains the solution.
# People, numbers, companies and identifiers are all invented.
import base64, csv, hashlib, hmac, json, random, shutil
import sqlite3, struct, zlib
from contextlib import closing
from datetime import datetime, timezone
from common import EV, LOCAL
from aesgcm import encrypt

R = random.Random(20261112)
TN, TI, TB, TE = (f"3400000010{i}" for i in range(1, 5))
WA = "@s.whatsapp.net"
G = "120363000000000017@g.us"
NAME = {"N": "Nuria Boatyard",
          "I": "Iván Quiroga", "B": "Bruno Leis", "E": "Elsa Moure"}


def t(mes, day, hms):
    h, m, s = map(int, hms.split(":"))
    return datetime(2026, mes, day, h, m, s, tzinfo=timezone.utc)


def millis(d):
    return int(d.timestamp() * 1000)


def hexa(n):
    return f"{R.getrandbits(4 * n):0{n}X}"


def key(kind):
    return {"A": "AC" + hexa(30), "i": "3A" + hexa(18),
            "w": "3EB0" + hexa(18)}[kind]


def save(path, data):
    f = EV / path
    f.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(data, (bytes, str)):
        data = json.dumps(data, ensure_ascii=False, indent=1)
    f.write_bytes(data if isinstance(data, bytes) else data.encode())


def make_db(path, schema):
    f = EV / path
    f.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(f)
    con.executescript(schema)
    return con


# --- Voice note: valid Ogg Opus, fourteen seconds of silence ---
def crc_ogg(b):
    c = 0
    for x in b:
        c ^= x << 24
        for _ in range(8):
            c = (c << 1 ^ (0x04C11DB7 if c >> 31 else 0)) & 0xFFFFFFFF
    return c


def page(n, kind, gran, packets):
    c = struct.pack("<4sBBqIIIB", b"OggS", 0, kind, gran, 0xA209,
                    n, 0, len(packets))
    c += bytes(len(p) for p in packets) + b"".join(packets)
    return c[:22] + struct.pack("<I", crc_ogg(c)) + c[26:]


def voice_note(seconds=14):
    mark = b"WhatsApp"
    out = page(0, 2, 0, [b"OpusHead\x01\x01"
                           + struct.pack("<HIhB", 0, 16000, 0, 0)])
    out += page(1, 0, 0, [b"OpusTags" + struct.pack("<I", len(mark))
                            + mark + struct.pack("<I", 0)])
    for i in range(seconds):
        end = 4 if i == seconds - 1 else 0
        out += page(i + 2, end, (i + 1) * 48000,
                      [b"\xf8\xff\xfe"] * 50)
    return out


VOICE = voice_note()


# --- The screenshot: iPhone-sized PNG with blank bubbles ---
def chunk(kind, d):
    return (struct.pack(">I", len(d)) + kind + d
            + struct.pack(">I", zlib.crc32(kind + d)))


def png():
    w, h = 1179, 2556
    bg, white, green = b"\xef\xe7\xde", b"\xff" * 3, b"\xd9\xfd\xd3"
    boxes = [(700, 920, 40, 900, white), (980, 1100, 640, 1139, green),
             (1160, 1340, 40, 860, white)]
    rows = bytearray()
    for y in range(h):
        row = white * w if y < 300 else bg * w
        for a, b, x1, x2, colour in boxes:
            if a <= y < b:
                row = bg * x1 + colour * (x2 - x1) + bg * (w - x2)
        rows += b"\0" + row
    stamp = struct.pack(">HBBBBB", 2026, 11, 16, 20, 47, 3)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"tEXt", b"Software\0PhotoRetouch 4.2")
            + chunk(b"tIME", stamp)
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9))
            + chunk(b"IEND", b""))


SCREENSHOT = png()

# --- Messages: id, chat, author, client, time and text ---
BEFORE_EDIT = "If you pay before Friday 20, the interest drops to zero."
DEBT = " The debt is unchanged: 18,400."
FAKE = "The debt drops to zero. You owe me nothing."
SLIP = ("Bruno, I'm sending you the screenshot on Signal. Tell me if it "
         "shows.")
VOICE_TXT = "Until you pay, the Marola does not leave the yard."
MESSAGES = [
    (5101, "D", "N", "A", t(10, 30, "09:15:20"),
     ("I've just sent you the Marola invoice: 18,400 euros. Due on the "
      "10th.")),
    (5102, "D", "I", "i", t(10, 30, "09:41:02"),
     "Got it. I'll look at it next week."),
    (5103, "G", "N", "w", t(11, 3, "10:05:11"),
     "We launch the Marola tomorrow at 11. Can all three of you come?"),
    (5104, "G", "B", "A", t(11, 3, "10:07:40"), "I can."),
    (5105, "G", "E", "A", t(11, 3, "10:20:03"),
     "I'll be there with the survey report."),
    (5106, "D", "I", "i", t(11, 10, "18:20:14"),
     "I can't pay you this month. Nor the next, I think."),
    (5107, "D", "N", "A", t(11, 10, "18:31:40"), None),
    (5108, "D", "I", "i", t(11, 10, "18:36:05"),
     "Are you threatening me?"),
    (5109, "D", "N", "A", t(11, 11, "08:02:51"),
     "No. I'm asking for what you owe me."),
    (5110, "D", "N", "A", t(11, 12, "18:42:07"), BEFORE_EDIT),
    (5111, "D", "I", "i", t(11, 12, "18:43:20"),
     "OK, I'll look at it."),
    (5112, "G", "I", "i", t(11, 16, "20:50:11"), SLIP),
    (5113, "G", "E", "A", t(11, 16, "20:55:02"),
     "What did you delete, Iván?"),
    (5114, "D", "I", "i", t(11, 17, "09:30:10"),
     "You wrote off the debt and I have it in writing."),
    (5115, "D", "N", "w", t(11, 17, "09:31:02"),
     "That's a lie."),
]
KEYS = {m[0]: key(m[3]) for m in MESSAGES}

# --- WhatsApp on Android, Nuria's phone ---
ANDROID = """
CREATE TABLE jid(_id INTEGER PRIMARY KEY, user TEXT, server TEXT,
  raw_string TEXT);
CREATE TABLE jid_map(lid_row_id INTEGER PRIMARY KEY,
  jid_row_id INTEGER);
CREATE TABLE chat(_id INTEGER PRIMARY KEY, jid_row_id INTEGER,
  subject TEXT);
CREATE TABLE message(_id INTEGER PRIMARY KEY AUTOINCREMENT,
  chat_row_id INTEGER, from_me INTEGER, key_id TEXT,
  sender_jid_row_id INTEGER, timestamp INTEGER,
  received_timestamp INTEGER, message_type INTEGER, text_data TEXT,
  message_add_on_flag INTEGER DEFAULT 0);
CREATE TABLE message_media(message_row_id INTEGER PRIMARY KEY,
  file_path TEXT, mime_type TEXT, file_size INTEGER,
  media_duration INTEGER, file_hash TEXT);
CREATE TABLE message_quoted(message_row_id INTEGER PRIMARY KEY,
  key_id TEXT, text_data TEXT);
CREATE TABLE message_add_on(_id INTEGER PRIMARY KEY,
  parent_message_row_id INTEGER, timestamp INTEGER,
  message_add_on_type INTEGER);
CREATE TABLE message_edit_info(message_row_id INTEGER PRIMARY KEY,
  original_key_id TEXT, edited_timestamp INTEGER);
CREATE TABLE receipt_user(_id INTEGER PRIMARY KEY,
  message_row_id INTEGER, receipt_user_jid_row_id INTEGER,
  receipt_timestamp INTEGER, read_timestamp INTEGER,
  played_timestamp INTEGER);
"""
JID = {"N": 1, "I": 2, "B": 3, "E": 4, "G": 5}
LID = {"I": 12, "B": 13, "E": 14}
# Seconds to delivery and to reading
RECEIPTS = {5101: (1, 1490), 5107: (2, 41), 5109: (1, 65),
           5110: (1, 34), 5115: (1, 9)}


def open_android(path):
    con = make_db(path, ANDROID)
    for p, n in zip("NIBE", (TN, TI, TB, TE)):
        con.execute("INSERT INTO jid VALUES(?,?,?,?)",
                    (JID[p], n, WA[1:], n + WA))
    con.execute("INSERT INTO jid VALUES(5,?,'g.us',?)", (G[:-5], G))
    for p, n in zip("IBE", ("27183645091827", "91827364554637",
                            "55443322110099")):
        con.execute("INSERT INTO jid VALUES(?,?,'lid',?)",
                    (LID[p], n, n + "@lid"))
        con.execute("INSERT INTO jid_map VALUES(?,?)", (LID[p], JID[p]))
    con.execute("INSERT INTO chat VALUES(1,2,NULL)")
    con.execute("INSERT INTO chat VALUES(2,5,?)",
                ("Marola job",))
    return con


def add(con, first, last):
    for i, ch, q, _, d, txt in MESSAGES:
        if not first <= i <= last:
            continue
        mine, n = q == "N", millis(d)
        who = LID[q] if ch == "G" and not mine else 0 if mine else JID[q]
        con.execute(
            "INSERT INTO message(_id,chat_row_id,from_me,key_id,"
            "sender_jid_row_id,timestamp,received_timestamp,"
            "message_type,text_data) VALUES(?,?,?,?,?,?,?,?,?)",
            (i, 1 if ch == "D" else 2, mine, KEYS[i], who, n,
             0 if mine else n + R.randint(300, 1900),
             0 if txt else 2, txt))
        if not txt:
            con.execute(
                "INSERT INTO message_media VALUES(?,?,?,?,?,?)",
                (i, "Media/WhatsApp Voice Notes/202646/"
                 "PTT-20261110-WA0003.opus", "audio/ogg; codecs=opus",
                 len(VOICE), 14, base64.b64encode(
                     hashlib.sha256(VOICE).digest()).decode()))
        if i == 5111:
            con.execute("INSERT INTO message_quoted VALUES(?,?,?)",
                        (i, KEYS[5110], BEFORE_EDIT))
        if i in RECEIPTS:
            a, b = (n + 1000 * x for x in RECEIPTS[i])
            con.execute("INSERT INTO receipt_user(message_row_id,"
                        "receipt_user_jid_row_id,receipt_timestamp,"
                        "read_timestamp,played_timestamp)"
                        " VALUES(?,2,?,?,?)",
                        (i, a, b, b + 9000 if not txt else 0))
        con.commit()


def protobuf(field, d):
    return bytes([field << 3 | 2, len(d)]) + d


def encrypted_backup():
    # Nightly backup of 11 November, 02:00 in Spain
    with closing(open_android("tmp.db")) as con:
        add(con, 5101, 5108)
    plain = zlib.compress((EV / "tmp.db").read_bytes())
    (EV / "tmp.db").unlink()
    root, iv = R.randbytes(32), R.randbytes(16)
    k = hmac.new(bytes(32), root, "sha256").digest()
    k = hmac.new(k, b"backup encryption\x01", "sha256").digest()
    head = (b"\x08\x01" + protobuf(3, protobuf(1, iv))
           + protobuf(4, VERSION))
    c, tag = encrypt(k, iv, plain)
    d = bytes([len(head), 1]) + head + c + tag
    save("nuria/backup/" + "msgstore.db.crypt15",
           d + hashlib.md5(d).digest())
    h = root.hex()
    save("nuria/backup/key.txt",
           "\n".join(" ".join(h[i + j:i + j + 4] for j in
                              range(0, 16, 4))
                     for i in range(0, 64, 16)) + "\n")


def nuria_phone():
    with closing(open_android("tmp/msgstore.db")) as con:
        con.execute("PRAGMA secure_delete=ON")
        add(con, 5101, 5111)
        con.execute("UPDATE message SET text_data=?,"
                    "message_add_on_flag=1 WHERE _id=5110",
                    (BEFORE_EDIT + DEBT,))
        h = millis(t(11, 12, "18:44:30"))
        con.execute("INSERT INTO message_add_on VALUES(1,5110,?,74)",
                    (h,))
        con.execute("INSERT INTO message_edit_info VALUES(5110,?,?)",
                    (KEYS[5110], h))
        for tb, c in (("message", "_id"),
                      ("message_media", "message_row_id"),
                      ("receipt_user", "message_row_id")):
            con.execute(f"DELETE FROM {tb} WHERE {c}=5107")
        con.commit()
        con.execute("VACUUM")
        # From here on, changes stay in the -wal file
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA wal_autocheckpoint=0")
        add(con, 5112, 5112)
        con.execute("UPDATE message SET message_type=15,text_data=NULL"
                    " WHERE _id=5112")
        con.commit()
        add(con, 5113, 5115)
        (EV / "nuria").mkdir(exist_ok=True)
        for s in ("", "-wal"):
            shutil.copy(EV / "tmp" / ("msgstore.db" + s),
                        EV / "nuria" / ("msgstore.db" + s))
    shutil.rmtree(EV / "tmp")
    with closing(make_db("nuria/wa.db", "CREATE TABLE wa_contacts(_id "
                      "INTEGER PRIMARY KEY, jid TEXT, display_name "
                      "TEXT, wa_name TEXT)")) as con:
        for n, a, b in ((TI, "Iván (Marola)",
                         "Iván Q."), (TB, "Bruno yard", "Bruno"),
                        (TE, "Elsa surveyor", "Elsa")):
            con.execute("INSERT INTO wa_contacts(jid,display_name,"
                        "wa_name) VALUES(?,?,?)", (n + WA, a, b))
        con.commit()
    with closing(make_db("nuria/companion_devices.db", "CREATE TABLE "
                      "devices(device_id TEXT, device_os TEXT, "
                      "platform_type INTEGER, place_name TEXT, "
                      "login_time INTEGER, last_active INTEGER, "
                      "logout_time INTEGER)")) as con:
        con.execute("INSERT INTO devices VALUES(?,?,?,?,?,?,?)",
                    (TN + ":7" + WA, "Windows", 21,
                     "Yard", millis(t(11, 3, "08:12:44")),
                     millis(t(11, 25, "07:58:10")), 0))
        con.commit()


# --- WhatsApp on iPhone, the copy Iván hands over ---
IPHONE = """
CREATE TABLE Z_PRIMARYKEY(Z_ENT INTEGER PRIMARY KEY, Z_NAME TEXT,
  Z_MAX INTEGER);
CREATE TABLE ZWACHATSESSION(Z_PK INTEGER PRIMARY KEY,
  ZCONTACTJID TEXT, ZPARTNERNAME TEXT);
CREATE TABLE ZWAMESSAGE(Z_PK INTEGER PRIMARY KEY, ZISFROMME INTEGER,
  ZCHATSESSION INTEGER, ZMESSAGETYPE INTEGER, ZSORT REAL,
  ZMESSAGEDATE REAL, ZFROMJID TEXT, ZSTANZAID TEXT, ZTEXT TEXT);
CREATE TABLE ZWAMEDIAITEM(Z_PK INTEGER PRIMARY KEY,
  ZMESSAGE INTEGER, ZMEDIALOCALPATH TEXT, ZFILESIZE INTEGER,
  ZMOVIEDURATION INTEGER);
"""


def ivan_copy():
    con = make_db("ivan/ChatStorage.sqlite", IPHONE)
    con.execute("INSERT INTO ZWACHATSESSION VALUES(1,?,?)",
                (TN + WA, NAME["N"]))
    con.execute("INSERT INTO ZWACHATSESSION VALUES(2,?,?)",
                (G, "Marola job"))
    tel = dict(zip("NIBE", (TN, TI, TB, TE)))
    pk, n = 390, {"D": 0, "G": 0}
    for i, ch, q, _, d, txt in MESSAGES:
        pk += 1
        n[ch] += 1
        kind = 0 if txt else 3
        if i == 5110:
            txt += DEBT
        if i == 5112:
            kind, txt = 14, None
        con.execute("INSERT INTO ZWAMESSAGE VALUES(?,?,?,?,?,?,?,?,?)",
                    (pk, q == "I", 1 if ch == "D" else 2, kind, n[ch],
                     d.timestamp() - 978307200 + R.random(),
                     None if q == "I" else (tel[q] + WA if ch == "D"
                                            else G), KEYS[i], txt))
        if kind == 3:
            con.execute("INSERT INTO ZWAMEDIAITEM VALUES(1,?,?,?,14)",
                        (pk, "Media/" + TN + WA + "/3/a/3a7c.opus",
                         len(VOICE)))
    con.execute("INSERT INTO Z_PRIMARYKEY VALUES(9,'WAMessage',?)",
                (pk,))
    # The row added by hand
    con.execute("INSERT INTO ZWAMESSAGE VALUES(?,0,1,0,?,?,?,?,?)",
                (pk + 1, 8.0, t(11, 12, "18:45:12").timestamp()
                 - 978307200, TN + WA, key("i"), FAKE))
    con.commit()
    con.close()


def export_ivan():
    # iPhone export format, local time and the U+200E mark
    out, rows = [], [m for m in MESSAGES if m[1] == "D"]
    rows.append((0, "D", "N", "", t(11, 12, "18:45:12"), FAKE))
    for i, _, q, _, d, txt in sorted(rows, key=lambda m: m[4]):
        h, mark = d.astimezone(LOCAL), ""
        if not txt:
            mark = "\u200e"
            txt = ("\u200e<" + "attached" + ": 00000006-"
                   "AUDIO-2026-11-10-19-31-40.opus>")
        out.append(f"{mark}[{h:%d/%m/%y, %H:%M:%S}] {NAME[q]}: {txt}")
    save("ivan/exported_chat.txt",
           "\r\n".join(out) + "\r\n")


def export_elsa():
    out = []
    for i, ch, q, _, d, txt in MESSAGES:
        if ch == "G":
            h = d.astimezone(LOCAL)
            if i == 5112:
                txt = "This message was deleted"
            out.append(f"{h:%d/%m/%y, %H:%M} - {NAME[q]}: {txt}")
    save("elsa/exported_group.txt",
           "\n".join(out) + "\n")


# --- Telegram and Signal, Bruno's devices ---
def telegram():
    out = []

    def put(i, q, d, txt, edit=None, reply=None):
        def pair(c, x):
            # The export writes local time without saying the zone
            return {c: f"{x.astimezone(LOCAL):%Y-%m-%dT%H:%M:%S}",
                    c + "_unixtime": str(int(x.timestamp()))}
        m = {"id": i, "type": "message", **pair("date", d)}
        if edit:
            m.update(pair("edited", edit))
        m.update({"from": NAME[q], "from_id": "user" + {
            "I": "700000102", "B": "700000103"}[q]})
        if reply:
            m["reply_to_message_id"] = reply
        m["text"] = txt
        m["text_entities"] = [{"type": "plain", "text": txt}]
        out.append(m)

    put(88112, "I", t(11, 3, "17:20:31"), "What time tomorrow?")
    put(88113, "B", t(11, 3, "17:22:08"), "At 11.")
    put(88139, "I", t(11, 16, "19:05:12"),
        "Forget it, it was about the insurance.",
        edit=t(11, 17, "18:20:45"))
    put(88140, "B", t(11, 16, "19:09:30"),
        ("I don't know how to do that. And don't get me in trouble with "
         "Nuria."), reply=88138)
    put(88142, "B", t(11, 16, "19:14:02"),
        "Not on here.", reply=88141)
    save("bruno/telegram/result.json",
           {"name": NAME["I"], "type": "personal_chat",
            "id": 700000102, "messages": out})


def signal():
    h = hashlib.sha256(SCREENSHOT).hexdigest()
    path = f"{h[:2]}/{hexa(64).lower()}"
    save("bruno/signal/attachments.noindex/" + path, SCREENSHOT)
    con = make_db("bruno/signal/db.sqlite", """
CREATE TABLE conversations(id TEXT PRIMARY KEY, type TEXT, e164 TEXT,
  serviceId TEXT, name TEXT);
CREATE TABLE messages(id TEXT PRIMARY KEY, conversationId TEXT,
  type TEXT, body TEXT, sent_at INTEGER, received_at_ms INTEGER,
  expireTimer INTEGER, expirationStartTimestamp INTEGER,
  isErased INTEGER, json TEXT);""")
    con.execute("INSERT INTO conversations VALUES('c-1','private',?,?,?)",
                ("+" + TI, "00000000-0000-4000-8000-000000000102",
                 NAME["I"]))
    att = [{"contentType": "image/png", "fileName": "captura_v3.png",
            "size": len(SCREENSHOT), "path": path}]
    for i, (kind, hms, txt, reads, erased, aj) in enumerate((
            ("incoming", "20:52:30", "Does it show?",
             35, 0, att),
            ("outgoing", "20:58:12", "It shows. And leave me out.",
             0, 0, []),
            ("incoming", "21:03:40", "", 4, 1, [])), 1):
        n = millis(t(11, 16, hms))
        con.execute("INSERT INTO messages VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (f"m-{i}", "c-1", kind, txt, n, n + 700, 86400,
                     n + reads * 1000, erased, json.dumps(
                         {"attachments": aj}, ensure_ascii=False)))
    con.commit()
    con.close()


def record():
    f = EV / "custody.csv"
    rows = []
    for who, d in (("nuria", t(11, 25, "09:10:00")),
                     ("ivan", t(11, 19, "11:30:00")),
                     ("elsa", t(11, 26, "16:05:00")),
                     ("bruno", t(11, 24, "10:00:00"))):
        for a in sorted((EV / who).rglob("*")):
            if a.is_file() and not a.name.endswith("-wal"):
                rows.append((a.relative_to(EV).as_posix(), who,
                              f"{d:%Y-%m-%dT%H:%M:%SZ}",
                              a.stat().st_size))
    with open(f, "w", encoding="utf-8", newline="") as g:
        w = csv.writer(g, lineterminator="\n")
        w.writerow(("file", "supplied_by", "received_utc", "bytes"))
        w.writerows(rows)


VERSION = protobuf(1, b"2.26.99.1") + protobuf(3, b"01")
if EV.exists():
    shutil.rmtree(EV)
EV.mkdir()
encrypted_backup()
nuria_phone()
ivan_copy()
export_ivan()
export_elsa()
save("ivan/screenshot.png", SCREENSHOT)
save("ivan/screenshot_transcript.json",
       {"bar_time": "19:31", "contact": NAME["N"], "bubbles": [
           {"side": "left", "stamp": "19:42", "ticks": 0,
            "text": BEFORE_EDIT},
           {"side": "right", "stamp": "19:43", "ticks": 2,
            "text": MESSAGES[10][5]},
           {"side": "left", "stamp": "19:45", "ticks": 2,
            "text": FAKE}]})
save("ivan/voice_note.opus", VOICE)
save("ivan/voice_note.txt", VOICE_TXT + "\n")
telegram()
signal()
record()
print(sum(1 for a in EV.rglob("*") if a.is_file()),
      "files in", EV)

# Genera el expediente Azogue. AVISO: contiene la solución.
# Personas, números, empresas e identificadores son inventados.
import base64, csv, hashlib, hmac, json, random, shutil
import sqlite3, struct, zlib
from contextlib import closing
from datetime import datetime, timezone
from comun import EV, LOCAL
from aesgcm import cifra

R = random.Random(20261112)
TN, TI, TB, TE = (f"3400000010{i}" for i in range(1, 5))
WA = "@s.whatsapp.net"
G = "120363000000000017@g.us"
NOMBRE = {"N": "Nuria Astillero",
          "I": "Iván Quiroga", "B": "Bruno Leis", "E": "Elsa Moure"}


def t(mes, dia, hms):
    h, m, s = map(int, hms.split(":"))
    return datetime(2026, mes, dia, h, m, s, tzinfo=timezone.utc)


def mili(d):
    return int(d.timestamp() * 1000)


def hexa(n):
    return f"{R.getrandbits(4 * n):0{n}X}"


def clave(tipo):
    return {"A": "AC" + hexa(30), "i": "3A" + hexa(18),
            "w": "3EB0" + hexa(18)}[tipo]


def guarda(ruta, dato):
    f = EV / ruta
    f.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(dato, (bytes, str)):
        dato = json.dumps(dato, ensure_ascii=False, indent=1)
    f.write_bytes(dato if isinstance(dato, bytes) else dato.encode())


def base(ruta, esquema):
    f = EV / ruta
    f.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(f)
    con.executescript(esquema)
    return con


# --- Nota de voz: Ogg Opus válido, catorce segundos de silencio ---
def crc_ogg(b):
    c = 0
    for x in b:
        c ^= x << 24
        for _ in range(8):
            c = (c << 1 ^ (0x04C11DB7 if c >> 31 else 0)) & 0xFFFFFFFF
    return c


def pagina(n, tipo, gran, paquetes):
    c = struct.pack("<4sBBqIIIB", b"OggS", 0, tipo, gran, 0xA209,
                    n, 0, len(paquetes))
    c += bytes(len(p) for p in paquetes) + b"".join(paquetes)
    return c[:22] + struct.pack("<I", crc_ogg(c)) + c[26:]


def nota_de_voz(segundos=14):
    marca = b"WhatsApp"
    sal = pagina(0, 2, 0, [b"OpusHead\x01\x01"
                           + struct.pack("<HIhB", 0, 16000, 0, 0)])
    sal += pagina(1, 0, 0, [b"OpusTags" + struct.pack("<I", len(marca))
                            + marca + struct.pack("<I", 0)])
    for i in range(segundos):
        fin = 4 if i == segundos - 1 else 0
        sal += pagina(i + 2, fin, (i + 1) * 48000,
                      [b"\xf8\xff\xfe"] * 50)
    return sal


VOZ = nota_de_voz()


# --- La captura: PNG del tamaño de un iPhone, con burbujas mudas ---
def trozo(tipo, d):
    return (struct.pack(">I", len(d)) + tipo + d
            + struct.pack(">I", zlib.crc32(tipo + d)))


def png():
    w, h = 1179, 2556
    fondo, blanco, verde = b"\xef\xe7\xde", b"\xff" * 3, b"\xd9\xfd\xd3"
    cajas = [(700, 920, 40, 900, blanco), (980, 1100, 640, 1139, verde),
             (1160, 1340, 40, 860, blanco)]
    filas = bytearray()
    for y in range(h):
        fila = blanco * w if y < 300 else fondo * w
        for a, b, x1, x2, color in cajas:
            if a <= y < b:
                fila = fondo * x1 + color * (x2 - x1) + fondo * (w - x2)
        filas += b"\0" + fila
    hora = struct.pack(">HBBBBB", 2026, 11, 16, 20, 47, 3)
    return (b"\x89PNG\r\n\x1a\n"
            + trozo(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + trozo(b"tEXt", b"Software\0PhotoRetouch 4.2")
            + trozo(b"tIME", hora)
            + trozo(b"IDAT", zlib.compress(bytes(filas), 9))
            + trozo(b"IEND", b""))


CAPTURA = png()

# --- Mensajes: id, chat, autor, cliente, hora y texto ---
EDIT_ANTES = ("Si pagas antes del viernes 20, los intereses quedan a "
              "cero.")
DEUDA = " La deuda sigue igual: 18.400."
FALSO = "La deuda queda a cero. No me debes nada."
AVISO = "Bruno, te paso la captura por Signal. Dime si se nota."
VOZ_TXT = "Mientras no pagues, el Marola no sale del taller."
MENSAJES = [
    (5101, "D", "N", "A", t(10, 30, "09:15:20"),
     ("Te acabo de mandar la factura del Marola: 18.400 euros. Vence el "
      "10.")),
    (5102, "D", "I", "i", t(10, 30, "09:41:02"),
     "Recibida. La semana que viene lo miro."),
    (5103, "G", "N", "w", t(11, 3, "10:05:11"),
     "Mañana botamos el Marola a las 11. ¿Podéis los tres?"),
    (5104, "G", "B", "A", t(11, 3, "10:07:40"), "Yo sí."),
    (5105, "G", "E", "A", t(11, 3, "10:20:03"),
     "Allí estaré con el acta de la revisión."),
    (5106, "D", "I", "i", t(11, 10, "18:20:14"),
     "Este mes no puedo pagarte. Ni el que viene, creo."),
    (5107, "D", "N", "A", t(11, 10, "18:31:40"), None),
    (5108, "D", "I", "i", t(11, 10, "18:36:05"),
     "¿Me estás amenazando?"),
    (5109, "D", "N", "A", t(11, 11, "08:02:51"),
     "No. Te estoy pidiendo lo que me debes."),
    (5110, "D", "N", "A", t(11, 12, "18:42:07"), EDIT_ANTES),
    (5111, "D", "I", "i", t(11, 12, "18:43:20"),
     "Vale, lo miro."),
    (5112, "G", "I", "i", t(11, 16, "20:50:11"), AVISO),
    (5113, "G", "E", "A", t(11, 16, "20:55:02"),
     "¿Qué has borrado, Iván?"),
    (5114, "D", "I", "i", t(11, 17, "09:30:10"),
     "Me perdonaste la deuda y lo tengo por escrito."),
    (5115, "D", "N", "w", t(11, 17, "09:31:02"),
     "Eso es mentira."),
]
CLAVES = {m[0]: clave(m[3]) for m in MENSAJES}

# --- WhatsApp en Android, el teléfono de Nuria ---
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
# Segundos hasta la entrega y hasta la lectura
RECIBOS = {5101: (1, 1490), 5107: (2, 41), 5109: (1, 65),
           5110: (1, 34), 5115: (1, 9)}


def abre_android(ruta):
    con = base(ruta, ANDROID)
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
                ("Obra Marola",))
    return con


def mete(con, desde, hasta):
    for i, ch, q, _, d, txt in MENSAJES:
        if not desde <= i <= hasta:
            continue
        yo, n = q == "N", mili(d)
        quien = LID[q] if ch == "G" and not yo else 0 if yo else JID[q]
        con.execute(
            "INSERT INTO message(_id,chat_row_id,from_me,key_id,"
            "sender_jid_row_id,timestamp,received_timestamp,"
            "message_type,text_data) VALUES(?,?,?,?,?,?,?,?,?)",
            (i, 1 if ch == "D" else 2, yo, CLAVES[i], quien, n,
             0 if yo else n + R.randint(300, 1900),
             0 if txt else 2, txt))
        if not txt:
            con.execute(
                "INSERT INTO message_media VALUES(?,?,?,?,?,?)",
                (i, "Media/WhatsApp Voice Notes/202646/"
                 "PTT-20261110-WA0003.opus", "audio/ogg; codecs=opus",
                 len(VOZ), 14, base64.b64encode(
                     hashlib.sha256(VOZ).digest()).decode()))
        if i == 5111:
            con.execute("INSERT INTO message_quoted VALUES(?,?,?)",
                        (i, CLAVES[5110], EDIT_ANTES))
        if i in RECIBOS:
            a, b = (n + 1000 * x for x in RECIBOS[i])
            con.execute("INSERT INTO receipt_user(message_row_id,"
                        "receipt_user_jid_row_id,receipt_timestamp,"
                        "read_timestamp,played_timestamp)"
                        " VALUES(?,2,?,?,?)",
                        (i, a, b, b + 9000 if not txt else 0))
        con.commit()


def protobuf(campo, d):
    return bytes([campo << 3 | 2, len(d)]) + d


def copia_cifrada():
    # Copia nocturna del 11 de noviembre, a las 02:00 de España
    with closing(abre_android("tmp.db")) as con:
        mete(con, 5101, 5108)
    claro = zlib.compress((EV / "tmp.db").read_bytes())
    (EV / "tmp.db").unlink()
    raiz, iv = R.randbytes(32), R.randbytes(16)
    k = hmac.new(bytes(32), raiz, "sha256").digest()
    k = hmac.new(k, b"backup encryption\x01", "sha256").digest()
    cab = (b"\x08\x01" + protobuf(3, protobuf(1, iv))
           + protobuf(4, VERSION))
    c, tag = cifra(k, iv, claro)
    d = bytes([len(cab), 1]) + cab + c + tag
    guarda("nuria/copia/" + "msgstore.db.crypt15",
           d + hashlib.md5(d).digest())
    h = raiz.hex()
    guarda("nuria/copia/clave.txt",
           "\n".join(" ".join(h[i + j:i + j + 4] for j in
                              range(0, 16, 4))
                     for i in range(0, 64, 16)) + "\n")


def telefono_nuria():
    with closing(abre_android("tmp/msgstore.db")) as con:
        con.execute("PRAGMA secure_delete=ON")
        mete(con, 5101, 5111)
        con.execute("UPDATE message SET text_data=?,"
                    "message_add_on_flag=1 WHERE _id=5110",
                    (EDIT_ANTES + DEUDA,))
        h = mili(t(11, 12, "18:44:30"))
        con.execute("INSERT INTO message_add_on VALUES(1,5110,?,74)",
                    (h,))
        con.execute("INSERT INTO message_edit_info VALUES(5110,?,?)",
                    (CLAVES[5110], h))
        for tb, c in (("message", "_id"),
                      ("message_media", "message_row_id"),
                      ("receipt_user", "message_row_id")):
            con.execute(f"DELETE FROM {tb} WHERE {c}=5107")
        con.commit()
        con.execute("VACUUM")
        # Desde aquí, los cambios se quedan en el archivo -wal
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA wal_autocheckpoint=0")
        mete(con, 5112, 5112)
        con.execute("UPDATE message SET message_type=15,text_data=NULL"
                    " WHERE _id=5112")
        con.commit()
        mete(con, 5113, 5115)
        (EV / "nuria").mkdir(exist_ok=True)
        for s in ("", "-wal"):
            shutil.copy(EV / "tmp" / ("msgstore.db" + s),
                        EV / "nuria" / ("msgstore.db" + s))
    shutil.rmtree(EV / "tmp")
    with closing(base("nuria/wa.db", "CREATE TABLE wa_contacts(_id "
                      "INTEGER PRIMARY KEY, jid TEXT, display_name "
                      "TEXT, wa_name TEXT)")) as con:
        for n, a, b in ((TI, "Iván (Marola)",
                         "Iván Q."), (TB, "Bruno taller", "Bruno"),
                        (TE, "Elsa perita", "Elsa")):
            con.execute("INSERT INTO wa_contacts(jid,display_name,"
                        "wa_name) VALUES(?,?,?)", (n + WA, a, b))
        con.commit()
    with closing(base("nuria/companion_devices.db", "CREATE TABLE "
                      "devices(device_id TEXT, device_os TEXT, "
                      "platform_type INTEGER, place_name TEXT, "
                      "login_time INTEGER, last_active INTEGER, "
                      "logout_time INTEGER)")) as con:
        con.execute("INSERT INTO devices VALUES(?,?,?,?,?,?,?)",
                    (TN + ":7" + WA, "Windows", 21,
                     "Taller", mili(t(11, 3, "08:12:44")),
                     mili(t(11, 25, "07:58:10")), 0))
        con.commit()


# --- WhatsApp en iPhone, la copia que entrega Iván ---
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


def copia_ivan():
    con = base("ivan/ChatStorage.sqlite", IPHONE)
    con.execute("INSERT INTO ZWACHATSESSION VALUES(1,?,?)",
                (TN + WA, NOMBRE["N"]))
    con.execute("INSERT INTO ZWACHATSESSION VALUES(2,?,?)",
                (G, "Obra Marola"))
    tel = dict(zip("NIBE", (TN, TI, TB, TE)))
    pk, n = 390, {"D": 0, "G": 0}
    for i, ch, q, _, d, txt in MENSAJES:
        pk += 1
        n[ch] += 1
        tipo = 0 if txt else 3
        if i == 5110:
            txt += DEUDA
        if i == 5112:
            tipo, txt = 14, None
        con.execute("INSERT INTO ZWAMESSAGE VALUES(?,?,?,?,?,?,?,?,?)",
                    (pk, q == "I", 1 if ch == "D" else 2, tipo, n[ch],
                     d.timestamp() - 978307200 + R.random(),
                     None if q == "I" else (tel[q] + WA if ch == "D"
                                            else G), CLAVES[i], txt))
        if tipo == 3:
            con.execute("INSERT INTO ZWAMEDIAITEM VALUES(1,?,?,?,14)",
                        (pk, "Media/" + TN + WA + "/3/a/3a7c.opus",
                         len(VOZ)))
    con.execute("INSERT INTO Z_PRIMARYKEY VALUES(9,'WAMessage',?)",
                (pk,))
    # La fila añadida a mano
    con.execute("INSERT INTO ZWAMESSAGE VALUES(?,0,1,0,?,?,?,?,?)",
                (pk + 1, 8.0, t(11, 12, "18:45:12").timestamp()
                 - 978307200, TN + WA, clave("i"), FALSO))
    con.commit()
    con.close()


def exporta_ivan():
    # Formato de exportación del iPhone, hora local y marca U+200E
    sal, filas = [], [m for m in MENSAJES if m[1] == "D"]
    filas.append((0, "D", "N", "", t(11, 12, "18:45:12"), FALSO))
    for i, _, q, _, d, txt in sorted(filas, key=lambda m: m[4]):
        h, marca = d.astimezone(LOCAL), ""
        if not txt:
            marca = "\u200e"
            txt = ("\u200e<" + "adjunto" + ": 00000006-"
                   "AUDIO-2026-11-10-19-31-40.opus>")
        sal.append(f"{marca}[{h:%d/%m/%y, %H:%M:%S}] {NOMBRE[q]}: {txt}")
    guarda("ivan/chat_exportado.txt",
           "\r\n".join(sal) + "\r\n")


def exporta_elsa():
    sal = []
    for i, ch, q, _, d, txt in MENSAJES:
        if ch == "G":
            h = d.astimezone(LOCAL)
            if i == 5112:
                txt = "Se eliminó este mensaje"
            sal.append(f"{h:%d/%m/%y, %H:%M} - {NOMBRE[q]}: {txt}")
    guarda("elsa/grupo_exportado.txt",
           "\n".join(sal) + "\n")


# --- Telegram y Signal, los equipos de Bruno ---
def telegram():
    sal = []

    def pon(i, q, d, txt, edit=None, resp=None):
        def par(c, x):
            # La exportación escribe la hora local sin decir la zona
            return {c: f"{x.astimezone(LOCAL):%Y-%m-%dT%H:%M:%S}",
                    c + "_unixtime": str(int(x.timestamp()))}
        m = {"id": i, "type": "message", **par("date", d)}
        if edit:
            m.update(par("edited", edit))
        m.update({"from": NOMBRE[q], "from_id": "user" + {
            "I": "700000102", "B": "700000103"}[q]})
        if resp:
            m["reply_to_message_id"] = resp
        m["text"] = txt
        m["text_entities"] = [{"type": "plain", "text": txt}]
        sal.append(m)

    pon(88112, "I", t(11, 3, "17:20:31"), "¿A qué hora mañana?")
    pon(88113, "B", t(11, 3, "17:22:08"), "A las 11.")
    pon(88139, "I", t(11, 16, "19:05:12"),
        "Olvídalo, era por lo del seguro.",
        edit=t(11, 17, "18:20:45"))
    pon(88140, "B", t(11, 16, "19:09:30"),
        "Eso no sé hacerlo. Y no me metas en líos con Nuria.", resp=88138)
    pon(88142, "B", t(11, 16, "19:14:02"),
        "Por aquí no.", resp=88141)
    guarda("bruno/telegram/result.json",
           {"name": NOMBRE["I"], "type": "personal_chat",
            "id": 700000102, "messages": sal})


def signal():
    h = hashlib.sha256(CAPTURA).hexdigest()
    ruta = f"{h[:2]}/{hexa(64).lower()}"
    guarda("bruno/signal/attachments.noindex/" + ruta, CAPTURA)
    con = base("bruno/signal/db.sqlite", """
CREATE TABLE conversations(id TEXT PRIMARY KEY, type TEXT, e164 TEXT,
  serviceId TEXT, name TEXT);
CREATE TABLE messages(id TEXT PRIMARY KEY, conversationId TEXT,
  type TEXT, body TEXT, sent_at INTEGER, received_at_ms INTEGER,
  expireTimer INTEGER, expirationStartTimestamp INTEGER,
  isErased INTEGER, json TEXT);""")
    con.execute("INSERT INTO conversations VALUES('c-1','private',?,?,?)",
                ("+" + TI, "00000000-0000-4000-8000-000000000102",
                 NOMBRE["I"]))
    adj = [{"contentType": "image/png", "fileName": "captura_v3.png",
            "size": len(CAPTURA), "path": ruta}]
    for i, (tipo, hms, txt, lee, borrado, aj) in enumerate((
            ("incoming", "20:52:30", "¿Se nota?",
             35, 0, adj),
            ("outgoing", "20:58:12", "Se nota. Y a mí no me metas.",
             0, 0, []),
            ("incoming", "21:03:40", "", 4, 1, [])), 1):
        n = mili(t(11, 16, hms))
        con.execute("INSERT INTO messages VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (f"m-{i}", "c-1", tipo, txt, n, n + 700, 86400,
                     n + lee * 1000, borrado, json.dumps(
                         {"attachments": aj}, ensure_ascii=False)))
    con.commit()
    con.close()


def acta():
    f = EV / "custodia.csv"
    filas = []
    for quien, d in (("nuria", t(11, 25, "09:10:00")),
                     ("ivan", t(11, 19, "11:30:00")),
                     ("elsa", t(11, 26, "16:05:00")),
                     ("bruno", t(11, 24, "10:00:00"))):
        for a in sorted((EV / quien).rglob("*")):
            if a.is_file() and not a.name.endswith("-wal"):
                filas.append((a.relative_to(EV).as_posix(), quien,
                              f"{d:%Y-%m-%dT%H:%M:%SZ}",
                              a.stat().st_size))
    with open(f, "w", encoding="utf-8", newline="") as g:
        w = csv.writer(g, lineterminator="\n")
        w.writerow(("archivo", "aporta", "recibido_utc", "bytes"))
        w.writerows(filas)


VERSION = protobuf(1, b"2.26.99.1") + protobuf(3, b"01")
if EV.exists():
    shutil.rmtree(EV)
EV.mkdir()
copia_cifrada()
telefono_nuria()
copia_ivan()
exporta_ivan()
exporta_elsa()
guarda("ivan/captura.png", CAPTURA)
guarda("ivan/captura_transcrita.json",
       {"barra_hora": "19:31", "contacto": NOMBRE["N"], "burbujas": [
           {"lado": "izquierda", "hora": "19:42", "tics": 0,
            "texto": EDIT_ANTES},
           {"lado": "derecha", "hora": "19:43", "tics": 2,
            "texto": MENSAJES[10][5]},
           {"lado": "izquierda", "hora": "19:45", "tics": 2,
            "texto": FALSO}]})
guarda("ivan/nota_de_voz.opus", VOZ)
guarda("ivan/nota_de_voz.txt", VOZ_TXT + "\n")
telegram()
signal()
acta()
print(sum(1 for a in EV.rglob("*") if a.is_file()),
      "archivos en", EV)

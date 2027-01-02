# Reads the evidence of the Azogue case. Standard library only.
import csv, json, shutil, sqlite3, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

EV = Path("evidence")
UTC = timezone.utc
# Mainland Spain in November: one hour ahead of UTC
LOCAL = timezone(timedelta(hours=1))


def ms(n):
    # Milliseconds since 1970 (WhatsApp on Android, Signal)
    return datetime(1970, 1, 1, tzinfo=UTC) + timedelta(milliseconds=n)


def secs(n):
    # Seconds since 1970 (Telegram)
    return ms(int(n) * 1000)


def apple(n):
    # Seconds since 1 January 2001 (WhatsApp on iPhone)
    return datetime(2001, 1, 1, tzinfo=UTC) + timedelta(seconds=n)


def stamp(d):
    return d.strftime("%d-%m %H:%M:%S")


def sql(path, query):
    # immutable=1: SQLite does not write, but ignores the -wal file too
    uri = Path(path).resolve().as_uri() + "?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    try:
        return con.execute(query).fetchall()
    finally:
        con.close()


def sql_wal(path, query):
    # Copies the database and its -wal elsewhere and opens the copy
    with tempfile.TemporaryDirectory() as d:
        for a in Path(path).parent.glob(Path(path).name + "*"):
            shutil.copy(a, d)
        con = sqlite3.connect(Path(d) / Path(path).name)
        try:
            return con.execute(query).fetchall()
        finally:
            con.close()


def read_json(*path):
    return json.loads(EV.joinpath(*path).read_text("utf-8"))


def read_csv(*path):
    with open(EV.joinpath(*path), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def client(key):
    # Kind of client, from the shape of the identifier. A hint only.
    if key.startswith("3A") and len(key) == 20:
        return "iOS"
    if key.startswith("3E") and len(key) == 22:
        return "web"
    return "Android" if len(key) == 32 else "?"


NURIA = EV / "nuria" / "msgstore.db"
IVAN = EV / "ivan" / "ChatStorage.sqlite"
SIGNAL = EV / "bruno" / "signal" / "db.sqlite"

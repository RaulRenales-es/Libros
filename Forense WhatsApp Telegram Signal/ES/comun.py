# Lectura de la evidencia del caso Azogue. Solo biblioteca estándar.
import csv, json, shutil, sqlite3, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

EV = Path("evidencia")
UTC = timezone.utc
# España peninsular en noviembre: una hora más que UTC
LOCAL = timezone(timedelta(hours=1))


def ms(n):
    # Milisegundos desde 1970 (WhatsApp en Android, Signal)
    return datetime(1970, 1, 1, tzinfo=UTC) + timedelta(milliseconds=n)


def seg(n):
    # Segundos desde 1970 (Telegram)
    return ms(int(n) * 1000)


def apple(n):
    # Segundos desde el 1 de enero de 2001 (WhatsApp en iPhone)
    return datetime(2001, 1, 1, tzinfo=UTC) + timedelta(seconds=n)


def hora(d):
    return d.strftime("%d-%m %H:%M:%S")


def sql(ruta, consulta):
    # immutable=1: SQLite no escribe, pero tampoco mira el archivo -wal
    uri = Path(ruta).resolve().as_uri() + "?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    try:
        return con.execute(consulta).fetchall()
    finally:
        con.close()


def sql_wal(ruta, consulta):
    # Copia la base y su -wal a otra carpeta y abre la copia
    with tempfile.TemporaryDirectory() as d:
        for a in Path(ruta).parent.glob(Path(ruta).name + "*"):
            shutil.copy(a, d)
        con = sqlite3.connect(Path(d) / Path(ruta).name)
        try:
            return con.execute(consulta).fetchall()
        finally:
            con.close()


def lee_json(*ruta):
    return json.loads(EV.joinpath(*ruta).read_text("utf-8"))


def lee_csv(*ruta):
    with open(EV.joinpath(*ruta), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def origen(clave):
    # Tipo de cliente según la forma del identificador. Es un indicio.
    if clave.startswith("3A") and len(clave) == 20:
        return "iOS"
    if clave.startswith("3E") and len(clave) == 22:
        return "web"
    return "Android" if len(clave) == 32 else "?"


NURIA = EV / "nuria" / "msgstore.db"
IVAN = EV / "ivan" / "ChatStorage.sqlite"
SIGNAL = EV / "bruno" / "signal" / "db.sqlite"

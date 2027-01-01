# Lectura de la evidencia del caso Celosía. Solo biblioteca estándar.
import csv, json, sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

EV = Path("evidencia")
UTC = timezone.utc


def epoch(s):
    # Segundos desde 1970 (ChatGPT, DeepSeek)
    return datetime.fromtimestamp(s, UTC)


def webkit(us):
    # Microsegundos desde el 1 de enero de 1601 (navegadores Chromium)
    return datetime(1601, 1, 1, tzinfo=UTC) + timedelta(microseconds=us)


def iso(t):
    # Texto ISO 8601. Sin zona se interpreta como UTC
    d = datetime.fromisoformat(t.replace("Z", "+00:00"))
    return d.astimezone(UTC) if d.tzinfo else d.replace(tzinfo=UTC)


def hora(d):
    return d.strftime("%d-%m %H:%M:%S")


def lee_json(*ruta):
    return json.loads(EV.joinpath(*ruta).read_text("utf-8"))


def lee_csv(*ruta):
    with open(EV.joinpath(*ruta), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def lee_jsonl(*ruta):
    t = EV.joinpath(*ruta).read_text("utf-8")
    return [json.loads(x) for x in t.splitlines()]


def sql(ruta, consulta):
    # mode=ro e immutable=1: SQLite no escribe en la evidencia
    uri = (EV / ruta).resolve().as_uri() + "?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    try:
        return con.execute(consulta).fetchall()
    finally:
        con.close()


def chats_gpt():
    sal = []
    for f in sorted((EV / "chatgpt").glob("conversations-*.json")):
        sal += json.loads(f.read_text("utf-8"))
    return sal


def texto(nodo):
    # Texto de un nodo de ChatGPT, o cadena vacía
    m = nodo.get("message")
    if not m:
        return ""
    c = m["content"]
    if c["content_type"] == "user_editable_context":
        return c["user_profile"]
    return " ".join(p for p in c.get("parts", []) if isinstance(p, str))


def rama(chat, hoja=None):
    # De la hoja a la raíz siguiendo «parent»; devuelve el camino
    m, n, sal = chat["mapping"], hoja or chat["current_node"], []
    while n:
        sal.append(m[n])
        n = m[n]["parent"]
    return sal[::-1]


def hojas(chat):
    m = chat["mapping"]
    return [i for i, n in m.items() if not n["children"]]

# Lectura de la evidencia del caso Lacre. Solo biblioteca estándar.
import csv, json, re
from datetime import datetime, timezone
from email import message_from_bytes, policy
from email.utils import parseaddr, parsedate_to_datetime
from pathlib import Path

EV = Path("evidencia")
UTC = timezone.utc
NUESTRO = "mx.valdecierzo.example"


def ruta(*partes):
    return EV.joinpath(*partes)


def lee_json(*partes):
    return json.loads(ruta(*partes).read_text("utf-8"))


def lee_jsonl(*partes):
    t = ruta(*partes).read_text("utf-8")
    return [json.loads(x) for x in t.splitlines()]


def lee_csv(*partes):
    with open(ruta(*partes), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def iso(t):
    return datetime.fromisoformat(t.replace("Z", "+00:00"))


def hora(d):
    # Siempre en UTC, para no mezclar husos
    d = iso(d) if isinstance(d, str) else d
    return d.astimezone(UTC).strftime("%d-%m %H:%M:%S")


def crudo(nombre):
    return ruta("correo", nombre + ".eml").read_bytes()


def correos():
    # Devuelve (nombre, mensaje) en orden de archivo
    for p in sorted(ruta("correo").glob("*.eml")):
        yield p.stem, message_from_bytes(p.read_bytes(), policy=policy.default)


def direccion(m, campo):
    return parseaddr(str(m.get(campo, "")))[1].lower()


def dominio(dire):
    return dire.rpartition("@")[2].lower()


def saltos(m):
    # Lista de (servidor que escribe, ip que se conectó, fecha).
    # La primera es la última que se añadió
    res = []
    for r in m.get_all("Received", []):
        texto, _, fecha = str(r).rpartition(";")
        por = re.search(r"\bby (\S+)", texto)
        ip = re.search(r"\[([\d.]+)\]", texto)
        res.append((por[1] if por else "?", ip[1] if ip else "?",
                    parsedate_to_datetime(fecha.strip())))
    return res


def entrada(m):
    # El salto que escribió nuestro propio servidor
    return next((s for s in saltos(m) if s[0] == NUESTRO), None)


def euros(cent):
    # Importes en céntimos enteros, sin decimales binarios
    return f"{cent // 100:,}.{cent % 100:02d}".translate(MILES)


MILES = str.maketrans(",.", ".,")


def centimos(t):
    a, _, b = t.partition(".")
    return int(a) * 100 + int((b + "00")[:2])

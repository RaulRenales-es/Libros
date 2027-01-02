# Lectura de la evidencia del caso Noria. Solo biblioteca estándar.
import csv, json
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

EV = Path("evidencia")
UTC = timezone.utc


def ruta(*partes):
    return EV.joinpath(*partes)


def lee_json(*partes):
    return json.loads(ruta(*partes).read_text("utf-8"))


def lee_csv(*partes):
    with open(ruta(*partes), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def iso(t):
    d = datetime.fromisoformat(t.replace("Z", "+00:00"))
    return d.astimezone(UTC)


def hora(t):
    # Acepta segundos desde 1970 o texto ISO. Devuelve UTC
    d = iso(t) if isinstance(t, str) else datetime.fromtimestamp(t, UTC)
    return d.strftime("%d-%m %H:%M")


def btc(sat):
    # De satoshis a bitcoin, sin decimales binarios
    return f"{Decimal(sat) / 10**8:.8f}"


def corta(t, n=6):
    return t if len(t) <= 2 * n + 1 else f"{t[:n+2]}…{t[-n:]}"


def txs_btc():
    # Transacciones de Bitcoin del caso, en orden de bloque
    t = lee_json("btc", "transacciones.json")
    return sorted(t, key=lambda x: x["status"]["block_height"])


def nombres():
    # Lo que se sabe de cada dirección y de dónde sale ese dato
    f = lee_csv("direcciones.csv")
    return {x["direccion"]: x["etiqueta"]
            for x in f}


def dir_sal(s):
    return s.get("scriptpubkey_address")


def dir_ent(e):
    return e["prevout"]["scriptpubkey_address"]

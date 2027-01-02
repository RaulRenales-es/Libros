# Reads the evidence of the Noria case. Standard library only.
import csv, json
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

EV = Path("evidence")
UTC = timezone.utc


def path(*parts):
    return EV.joinpath(*parts)


def read_json(*parts):
    return json.loads(path(*parts).read_text("utf-8"))


def read_csv(*parts):
    with open(path(*parts), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def iso(t):
    d = datetime.fromisoformat(t.replace("Z", "+00:00"))
    return d.astimezone(UTC)


def stamp(t):
    # Takes seconds since 1970 or ISO text. Returns UTC
    d = iso(t) if isinstance(t, str) else datetime.fromtimestamp(t, UTC)
    return d.strftime("%d-%m %H:%M")


def btc(sat):
    # From satoshis to bitcoin, with no binary fractions
    return f"{Decimal(sat) / 10**8:.8f}"


def short(t, n=6):
    return t if len(t) <= 2 * n + 1 else f"{t[:n+2]}…{t[-n:]}"


def btc_txs():
    # Bitcoin transactions of the case, in block order
    t = read_json("btc", "transactions.json")
    return sorted(t, key=lambda x: x["status"]["block_height"])


def names():
    # What is known about each address and where that comes from
    f = read_csv("addresses.csv")
    return {x["address"]: x["label"]
            for x in f}


def out_addr(s):
    return s.get("scriptpubkey_address")


def in_addr(e):
    return e["prevout"]["scriptpubkey_address"]

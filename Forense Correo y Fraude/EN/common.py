# Reads the evidence of the Lacre case. Standard library only.
import csv, json, re
from datetime import datetime, timezone
from email import message_from_bytes, policy
from email.utils import parseaddr, parsedate_to_datetime
from pathlib import Path

EV = Path("evidence")
UTC = timezone.utc
OURS = "mx.valdecierzo.example"


def path(*parts):
    return EV.joinpath(*parts)


def read_json(*parts):
    return json.loads(path(*parts).read_text("utf-8"))


def read_jsonl(*parts):
    t = path(*parts).read_text("utf-8")
    return [json.loads(x) for x in t.splitlines()]


def read_csv(*parts):
    with open(path(*parts), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def iso(t):
    return datetime.fromisoformat(t.replace("Z", "+00:00"))


def stamp(d):
    # Always in UTC, so as not to mix time zones
    d = iso(d) if isinstance(d, str) else d
    return d.astimezone(UTC).strftime("%d-%m %H:%M:%S")


def raw(name):
    return path("mail", name + ".eml").read_bytes()


def mails():
    # Returns (name, message) in file order
    for p in sorted(path("mail").glob("*.eml")):
        yield p.stem, message_from_bytes(p.read_bytes(), policy=policy.default)


def address(m, field):
    return parseaddr(str(m.get(field, "")))[1].lower()


def domain_of(addr):
    return addr.rpartition("@")[2].lower()


def hops(m):
    # List of (server that wrote it, connecting ip, date).
    # The first one is the last that was added
    res = []
    for r in m.get_all("Received", []):
        text, _, when = str(r).rpartition(";")
        by = re.search(r"\bby (\S+)", text)
        ip = re.search(r"\[([\d.]+)\]", text)
        res.append((by[1] if by else "?", ip[1] if ip else "?",
                    parsedate_to_datetime(when.strip())))
    return res


def entry(m):
    # The hop written by our own server
    return next((s for s in hops(m) if s[0] == OURS), None)


def euros(cent):
    # Amounts in whole cents, with no binary fractions
    return f"{cent // 100:,}.{cent % 100:02d}".translate(THOUSANDS)


THOUSANDS = str.maketrans(",.", ",.")


def cents(t):
    a, _, b = t.partition(".")
    return int(a) * 100 + int((b + "00")[:2])

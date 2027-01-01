# Reads the evidence of the Celosía case. Standard library only.
import csv, json, sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

EV = Path("evidence")
UTC = timezone.utc


def epoch(s):
    # Seconds since 1970 (ChatGPT, DeepSeek)
    return datetime.fromtimestamp(s, UTC)


def webkit(us):
    # Microseconds since 1 January 1601 (Chromium browsers)
    return datetime(1601, 1, 1, tzinfo=UTC) + timedelta(microseconds=us)


def iso(t):
    # ISO 8601 text. With no zone it is read as UTC
    d = datetime.fromisoformat(t.replace("Z", "+00:00"))
    return d.astimezone(UTC) if d.tzinfo else d.replace(tzinfo=UTC)


def stamp(d):
    return d.strftime("%d-%m %H:%M:%S")


def read_json(*path):
    return json.loads(EV.joinpath(*path).read_text("utf-8"))


def read_csv(*path):
    with open(EV.joinpath(*path), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read_jsonl(*path):
    t = EV.joinpath(*path).read_text("utf-8")
    return [json.loads(x) for x in t.splitlines()]


def sql(path, query):
    # mode=ro and immutable=1: SQLite does not write to the evidence
    uri = (EV / path).resolve().as_uri() + "?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    try:
        return con.execute(query).fetchall()
    finally:
        con.close()


def gpt_chats():
    out = []
    for f in sorted((EV / "chatgpt").glob("conversations-*.json")):
        out += json.loads(f.read_text("utf-8"))
    return out


def text(node):
    # Text of a ChatGPT node, or an empty string
    m = node.get("message")
    if not m:
        return ""
    c = m["content"]
    if c["content_type"] == "user_editable_context":
        return c["user_profile"]
    return " ".join(p for p in c.get("parts", []) if isinstance(p, str))


def branch(chat, leaf=None):
    # From leaf to root following "parent"; returns the path
    m, n, out = chat["mapping"], leaf or chat["current_node"], []
    while n:
        out.append(m[n])
        n = m[n]["parent"]
    return out[::-1]


def leaves(chat):
    m = chat["mapping"]
    return [i for i, n in m.items() if not n["children"]]

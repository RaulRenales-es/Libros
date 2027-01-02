# DKIM and SPF for learning: RSA-SHA256, relaxed/relaxed, ip4 and include.
import base64, hashlib, ipaddress, json, re
from pathlib import Path

DNS = Path("evidence") / "dns.json"
SHA256 = bytes.fromhex("3031300d060960864801650304020105000420")
OID = bytes.fromhex("300d06092a864886f70d0101010500")


def zone():
    return json.loads(DNS.read_text("utf-8"))["records"]


def split(msg):
    # Splits headers and body. Returns the list [(name, value)]
    hdr, _, body = msg.partition(b"\r\n\r\n")
    hdr = re.split(rb"\r\n(?![ \t])", hdr)
    return [tuple(c.split(b":", 1)) for c in hdr], body


def canon_hdr(name, value):
    v = re.sub(rb"[ \t]+", b" ", value.replace(b"\r\n", b"")).strip()
    return name.strip().lower() + b":" + v


def canon_body(c):
    lines = [re.sub(rb"[ \t]+", b" ", x).rstrip(b" ")
              for x in c.split(b"\r\n")]
    while lines and not lines[-1]:
        lines.pop()
    return b"".join(x + b"\r\n" for x in lines)


def body_hash(c):
    return base64.b64encode(hashlib.sha256(canon_body(c)).digest()).decode()


def tags(t):
    pairs = (x.split("=", 1) for x in t.split(";") if "=" in x)
    return {k.strip(): re.sub(r"\s+", "", v) for k, v in pairs}


def to_sign(hdrs, value):
    # What gets signed: the h= headers and the signature itself, emptied
    marks = tags(value.decode())
    rest, out = list(reversed(hdrs)), []
    for h in marks["h"].lower().encode().split(b":"):
        c = next((x for x in rest if x[0].strip().lower() == h), None)
        if c:
            rest.remove(c)
            out.append(canon_hdr(*c) + b"\r\n")
    emptied = re.sub(rb"(\bb=)[^;]*$", rb"\1", value)
    return b"".join(out) + canon_hdr(b"DKIM-Signature", emptied)


def padding(data, length):
    d = SHA256 + hashlib.sha256(data).digest()
    return int.from_bytes(b"\0\1" + b"\xff" * (length - len(d) - 3)
                          + b"\0" + d, "big")


def der(kind, b):
    n = len(b)
    k = (n.bit_length() + 7) // 8
    length = bytes([n]) if n < 128 else bytes([128 | k]) + n.to_bytes(k, "big")
    return bytes([kind]) + length + b


def public(n, e=65537):
    # Public key in the format published in the DNS
    ints = b"".join(der(2, x.to_bytes(x.bit_length() // 8 + 1, "big"))
                   for x in (n, e))
    return base64.b64encode(der(48, OID + der(3, b"\0" + der(48, ints))))


def read_der(b, i):
    n, i = b[i + 1], i + 2
    if n > 127:
        k = n & 127
        n, i = int.from_bytes(b[i:i + k], "big"), i + k
    return i, i + n


def read_public(p):
    b = base64.b64decode(p)
    i, _ = read_der(b, 0)
    _, i = read_der(b, i)
    i, _ = read_der(b, i)
    i, _ = read_der(b, i + 1)
    a, f = read_der(b, i)
    g, h = read_der(b, f)
    return int.from_bytes(b[a:f], "big"), int.from_bytes(b[g:h], "big")


def check(msg):
    # A list of (domain, body intact?, signature valid?)
    hdrs, body = split(msg)
    res = []
    for name, value in hdrs:
        if name.lower() != b"dkim-signature":
            continue
        t = tags(value.decode())
        txt = zone().get(f"{t['s']}._domainkey.{t['d']}", "")
        same = body_hash(body) == t["bh"]
        good = False
        if txt:
            n, e = read_public(tags(txt)["p"])
            length = (n.bit_length() + 7) // 8
            s = int.from_bytes(base64.b64decode(t["b"]), "big")
            good = pow(s, e, n) == padding(to_sign(hdrs, value), length)
        res.append((t["d"], same, good))
    return res


def spf(dom, ip, z=None):
    # Supports ip4, include and all. A real evaluator supports more
    z = z or zone()
    reg = z.get(dom, "")
    if not reg.startswith("v=spf1"):
        return "none"
    sign = {"-": "fail", "~": "softfail", "?": "neutral", "+": "pass"}
    for x in reg.split()[1:]:
        q, m = (x[0], x[1:]) if x[0] in sign else ("+", x)
        if m.startswith("ip4:"):
            net = ipaddress.ip_network(m[4:], strict=False)
            if ipaddress.ip_address(ip) in net:
                return sign[q]
        elif m.startswith("include:"):
            if spf(m[8:], ip, z) == "pass":
                return sign[q]
        elif m == "all":
            return sign[q]
    return "neutral"

# DKIM y SPF para aprender: RSA-SHA256, relaxed/relaxed, ip4 e include.
import base64, hashlib, ipaddress, json, re
from pathlib import Path

DNS = Path("evidencia") / "dns.json"
SHA256 = bytes.fromhex("3031300d060960864801650304020105000420")
OID = bytes.fromhex("300d06092a864886f70d0101010500")


def zona():
    return json.loads(DNS.read_text("utf-8"))["registros"]


def parte(msg):
    # Separa cabeceras y cuerpo. Devuelve la lista [(nombre, valor)]
    cab, _, cuerpo = msg.partition(b"\r\n\r\n")
    cab = re.split(rb"\r\n(?![ \t])", cab)
    return [tuple(c.split(b":", 1)) for c in cab], cuerpo


def canon_cab(nombre, valor):
    v = re.sub(rb"[ \t]+", b" ", valor.replace(b"\r\n", b"")).strip()
    return nombre.strip().lower() + b":" + v


def canon_cuerpo(c):
    lineas = [re.sub(rb"[ \t]+", b" ", x).rstrip(b" ")
              for x in c.split(b"\r\n")]
    while lineas and not lineas[-1]:
        lineas.pop()
    return b"".join(x + b"\r\n" for x in lineas)


def hash_cuerpo(c):
    return base64.b64encode(hashlib.sha256(canon_cuerpo(c)).digest()).decode()


def etiquetas(t):
    pares = (x.split("=", 1) for x in t.split(";") if "=" in x)
    return {k.strip(): re.sub(r"\s+", "", v) for k, v in pares}


def por_firmar(cabs, valor):
    # Los datos que se firman: las cabeceras de h= y la propia firma vacía
    marcas = etiquetas(valor.decode())
    resto, sale = list(reversed(cabs)), []
    for h in marcas["h"].lower().encode().split(b":"):
        c = next((x for x in resto if x[0].strip().lower() == h), None)
        if c:
            resto.remove(c)
            sale.append(canon_cab(*c) + b"\r\n")
    vacia = re.sub(rb"(\bb=)[^;]*$", rb"\1", valor)
    return b"".join(sale) + canon_cab(b"DKIM-Signature", vacia)


def relleno(datos, largo):
    d = SHA256 + hashlib.sha256(datos).digest()
    return int.from_bytes(b"\0\1" + b"\xff" * (largo - len(d) - 3)
                          + b"\0" + d, "big")


def der(tipo, b):
    n = len(b)
    k = (n.bit_length() + 7) // 8
    largo = bytes([n]) if n < 128 else bytes([128 | k]) + n.to_bytes(k, "big")
    return bytes([tipo]) + largo + b


def publica(n, e=65537):
    # Clave pública en el formato que se publica en el DNS
    ent = b"".join(der(2, x.to_bytes(x.bit_length() // 8 + 1, "big"))
                   for x in (n, e))
    return base64.b64encode(der(48, OID + der(3, b"\0" + der(48, ent))))


def lee_der(b, i):
    n, i = b[i + 1], i + 2
    if n > 127:
        k = n & 127
        n, i = int.from_bytes(b[i:i + k], "big"), i + k
    return i, i + n


def lee_publica(p):
    b = base64.b64decode(p)
    i, _ = lee_der(b, 0)
    _, i = lee_der(b, i)
    i, _ = lee_der(b, i)
    i, _ = lee_der(b, i + 1)
    a, f = lee_der(b, i)
    g, h = lee_der(b, f)
    return int.from_bytes(b[a:f], "big"), int.from_bytes(b[g:h], "big")


def comprueba(msg):
    # Una lista de (dominio, ¿cuerpo intacto?, ¿firma válida?)
    cabs, cuerpo = parte(msg)
    res = []
    for nombre, valor in cabs:
        if nombre.lower() != b"dkim-signature":
            continue
        t = etiquetas(valor.decode())
        txt = zona().get(f"{t['s']}._domainkey.{t['d']}", "")
        igual = hash_cuerpo(cuerpo) == t["bh"]
        vale = False
        if txt:
            n, e = lee_publica(etiquetas(txt)["p"])
            largo = (n.bit_length() + 7) // 8
            s = int.from_bytes(base64.b64decode(t["b"]), "big")
            vale = pow(s, e, n) == relleno(por_firmar(cabs, valor), largo)
        res.append((t["d"], igual, vale))
    return res


def spf(dom, ip, z=None):
    # Admite ip4, include y all. Un evaluador real admite más
    z = z or zona()
    reg = z.get(dom, "")
    if not reg.startswith("v=spf1"):
        return "none"
    signo = {"-": "fail", "~": "softfail", "?": "neutral", "+": "pass"}
    for x in reg.split()[1:]:
        q, m = (x[0], x[1:]) if x[0] in signo else ("+", x)
        if m.startswith("ip4:"):
            red = ipaddress.ip_network(m[4:], strict=False)
            if ipaddress.ip_address(ip) in red:
                return signo[q]
        elif m.startswith("include:"):
            if spf(m[8:], ip, z) == "pass":
                return signo[q]
        elif m == "all":
            return signo[q]
    return "neutral"

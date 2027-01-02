# Genera el expediente Lacre. CONTIENE LA SOLUCIÓN.
# Personas, empresas, bancos, dominios, cuentas e importes inventados.
import base64, hashlib, json, random, shutil
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
from firma import *

EV = Path("evidencia")
shutil.rmtree(EV, ignore_errors=True)
azar = random.Random(1907)
UTC = timezone.utc
V, O, G = "valdecierzo.example", "orbaneja.example", "orbaneia.example"
LIS, PHI = "asofundi.example", "archivo-seguro.example"
MAS, DIR = "envios-masivos.example", "correo-directo.example"
MX = "mx." + V
OFI, MOV = "203.0.113.20", "203.0.113.201"
ROBO, LAD, GEM = "198.51.100.77", "192.0.2.140", "198.51.100.45"


def escribe(nombre, c):
    p = EV / nombre
    p.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(c, (str, bytes)):
        c = json.dumps(c, indent=1, ensure_ascii=False) + "\n"
    p.write_bytes(c if isinstance(c, bytes) else c.encode("utf-8"))


def tabla(nombre, campos, filas):
    t = "\n".join(",".join(map(str, f)) for f in [campos] + filas)
    escribe(nombre, t + "\n")


def mad(t):
    # Hora de Madrid a UTC. El horario de verano acabó el 25 de octubre
    d = datetime.strptime("2026-" + t, "%Y-%m-%d %H:%M:%S")
    h = 2 if d < datetime(2026, 10, 25, 3) else 1
    return d.replace(tzinfo=timezone(timedelta(hours=h)))


def z(t):
    return mad(t).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


# --- Claves RSA de cada dominio, siempre las mismas ---
CRIBA = [p for p in range(3, 2000, 2)
         if all(p % q for q in range(3, int(p ** .5) + 1, 2))]


def primo():
    while True:
        n = azar.getrandbits(1024) | 3 << 1022 | 1
        if all(n % p for p in CRIBA) and n % 65537 != 1 \
                and pow(2, n - 1, n) == 1:
            return n


CLAVES, ZONA = {}, {}
for dom, sel in ((O, "s2026"), (G, "mail"), (V, "v1"), (LIS, "lista"),
                 (PHI, "k1"), (MAS, "k1")):
    p, q = primo(), primo()
    CLAVES[dom] = (sel, p * q, pow(65537, -1, (p - 1) * (q - 1)))
    ZONA[f"{sel}._domainkey.{dom}"] = ("v=DKIM1; k=rsa; p="
                                       + publica(p * q).decode())
ZONA.update({
    O: "v=spf1 ip4:203.0.113.64/28 -all",
    "rebotes." + O: "v=spf1 include:_spf.correonube.example -all",
    "_spf.correonube.example": "v=spf1 ip4:203.0.113.128/27 ~all",
    "_dmarc." + O: "v=DMARC1; p=reject; rua=mailto:dmarc@" + O,
    G: f"v=spf1 ip4:{GEM} -all", "_dmarc." + G: "v=DMARC1; p=reject",
    V: "v=spf1 ip4:203.0.113.16/28 -all", "_dmarc." + V: "v=DMARC1; p=none",
    LIS: "v=spf1 ip4:203.0.113.90 -all", "_dmarc." + LIS: "v=DMARC1; p=none",
    PHI: "v=spf1 ip4:198.51.100.60 -all",
    MAS: "v=spf1 ip4:198.51.100.128/26 -all"})
escribe("dns.json", {
    "consultado": "2026-11-25T09:30:00Z",
    "nota": "Coincide con el histórico de noviembre",
    "registros": dict(sorted(ZONA.items()))})


def sella(msg, dom):
    sel, n, d = CLAVES[dom]
    cabs, cuerpo = parte(msg)
    hay = {c[0].lower() for c in cabs}
    hs = [h for h in ("from", "to", "subject", "date", "message-id",
                      "in-reply-to", "reply-to") if h.encode() in hay]
    v = (f" v=1; a=rsa-sha256; c=relaxed/relaxed; d={dom}; s={sel};\r\n"
         f"\th={':'.join(hs)};\r\n\tbh={hash_cuerpo(cuerpo)};\r\n\tb=")
    s = pow(relleno(por_firmar(cabs, v.encode()), 256), d, n)
    b = base64.b64encode(s.to_bytes(256, "big")).decode()
    b = "\r\n\t ".join(b[i:i + 64] for i in range(0, len(b), 64))
    return b"DKIM-Signature:" + v.encode() + b.encode() + b"\r\n" + msg


def pal(t):
    if t.isascii():
        return t
    return "=?utf-8?B?" + base64.b64encode(t.encode()).decode() + "?="


def quien(nombre, dire):
    return f"{pal(nombre)} <{dire}>"


def recibe(de, ip, por, t):
    f = format_datetime(mad(t))
    return f"Received: from {de} ({de} [{ip}])\r\n\tby {por} with ESMTPS;" \
           f"\r\n\t{f}\r\n"


MAR = quien("Marta Ollero", "marta.ollero@" + V)
NUR = quien("Nuria Tejada", "nuria.tejada@" + O)
NUF = quien("Nuria Tejada", "nuria.tejada@" + G)
ALV = quien("Álvaro Quesada", "a.quesada@" + V)


def hilo(t, guid, *resp):
    # Thread-Index: cinco bytes de hora, un GUID y cinco por respuesta
    ini = datetime(1601, 1, 1, tzinfo=UTC)

    def ft(x):
        return int((mad(x) - ini).total_seconds()) * 10**7
    b = b"\1" + (ft(t) >> 24).to_bytes(5, "big") + guid
    base = ft(t) >> 24 << 24
    for r in resp:
        b += ((ft(r) - base) >> 18).to_bytes(4, "big")
        b += bytes([azar.randrange(256)])
    return "Thread-Index: " + base64.b64encode(b).decode() + "\r\n"


def arma(de, para, asunto, fecha, mid, texto, extra="", html=None, pdf=None):
    c = f"From: {de}\r\nTo: {para}\r\nSubject: {pal(asunto)}\r\n" \
        f"Date: {fecha}\r\nMessage-ID: <{mid}>\r\n{extra}MIME-Version: 1.0\r\n"
    tp = "Content-Type: text/plain; charset=utf-8\r\n" \
         "Content-Transfer-Encoding: 8bit\r\n\r\n"
    texto = texto.replace("\n", "\r\n") + "\r\n"
    if not (html or pdf):
        return (c + tp + texto).encode()
    lim = "=_" + hashlib.sha256(mid.encode()).hexdigest()[:16]
    tipo = "mixed" if pdf else "alternative"
    c += f'Content-Type: multipart/{tipo}; boundary="{lim}"\r\n\r\n' \
         f"--{lim}\r\n{tp}{texto}--{lim}\r\n"
    if html:
        c += tp.replace("plain", "html") + html + "\r\n"
    else:
        b = base64.b64encode(pdf[1]).decode()
        b = "\r\n".join(b[i:i + 76] for i in range(0, len(b), 76))
        c += f'Content-Type: application/pdf; name="{pdf[0]}"\r\n' \
             "Content-Disposition: attachment; " \
             f'filename="{pdf[0]}"\r\n' \
             f"Content-Transfer-Encoding: base64\r\n\r\n{b}\r\n"
    return (c + f"--{lim}--\r\n").encode()


def entrega(nombre, msg, sobre, de, ip, t, res, abajo=""):
    a = (f"Return-Path: <{sobre}>\r\n" + recibe(de, ip, MX, t)
         + f"Authentication-Results: {MX};\r\n\t" + res + "\r\n" + abajo)
    escribe(f"{'correo'}/{nombre}.eml", a.encode() + msg)


def res(s, sd, k, kd, d, dd):
    return (f"spf={s} smtp.mailfrom={sd};\r\n\tdkim={k} header.d={kd};"
            f"\r\n\tdmarc={d} header.from={dd}")


# --- Cuentas bancarias, con sus dígitos de control correctos ---
def iban(pais, bban):
    n = "".join(str(int(c, 36)) for c in bban + pais + "00")
    return f"{pais}{98 - int(n) % 97:02d}{bban}"


def espana(ent, suc, cta):
    def dc(x):
        r = 11 - sum(int(a) * 2**i for i, a in enumerate(x)) % 11
        return str({10: 1, 11: 0}.get(r, r))
    return iban("ES", ent + suc + dc("00" + ent + suc) + dc(cta) + cta)


BUENA = espana("9990", "0412", "0200118745")
MULA_A = espana("9991", "0077", "0300562218")
MULA_B = espana("9992", "0105", "0100983310")
MULA_C = espana("9991", "0031", "0300771904")
EMPRE = iban("LT", "9990000011827364")
PUENTE = iban("LT", "9990100045501287")
NUESTRA = espana("9993", "0001", "0200004471")


def junta(i):
    return " ".join(i[k:k + 4] for k in range(0, len(i), 4))


# --- La factura: el original y una edición añadida al final ---
def hoja(cta):
    filas = ("FUNDICIONES ORBANEJA, S.A.",
             "Factura FO-2026-1187",
             "Cliente: Hidraulica Valdecierzo, S.L.",
             "Carcasas de bomba, pedido VC-3320",
             "Total: 384.600,00 EUR",
             "Vencimiento: 13-11-2026",
             "IBAN: " + cta)
    t = "BT /F1 12 Tf 60 760 Td 22 TL\n"
    return (t + "".join(f"({x}) Tj T*\n" for x in filas) + "ET").encode()


def objeto(n, c):
    return f"{n} 0 obj\n".encode() + c + b"\nendobj\n"


def info(prog, clave, t):
    f = mad(t).strftime("D:%Y%m%d%H%M%S") + "+01'00'"
    return f"<< /Producer ({prog}) /{clave} ({f}) >>".encode()


def flujo(c):
    return f"<< /Length {len(c)} >>\nstream\n".encode() + c + b"\nendstream"


def cola(pos, ini, antes=None):
    x = "xref\n" + ("0 1\n0000000000 65535 f \n" if antes is None else "")
    for n, p in sorted(pos.items()):
        x += f"{n} 1\n{p:010d} 00000 n \n"
    prev = "" if antes is None else f" /Prev {antes}"
    return (x + f"trailer\n<< /Size 7 /Root 1 0 R /Info 6 0 R{prev} >>\n"
            f"startxref\n{ini}\n%%EOF\n").encode()


def pdf_original():
    b, pos = b"%PDF-1.4\n", {}
    for n, c in enumerate((
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            flujo(hoja(junta(BUENA))),
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            info("Gestion Orbaneja 8.2", "CreationDate", "11-02 08:58:12")),
            1):
        pos[n] = len(b)
        b += objeto(n, c)
    return b + cola(pos, len(b)), len(b)


PDF1, XREF = pdf_original()
pos, PDF2 = {}, PDF1
for n, c in ((4, flujo(hoja(junta(MULA_A)))),
             (6, info("PDF Retouch 5", "ModDate", "11-05 23:41:07"))):
    pos[n] = len(PDF2)
    PDF2 += objeto(n, c)
PDF2 += cola(pos, len(PDF2), XREF)

# --- Los correos ---
TEL = "+34 000 555 118"
FALSO = "+34 000 555 142"
PIE = "\n\nNuria Tejada\nFundiciones Orbaneja, S.A.\nTel. "
GU = bytes(azar.randrange(256) for _ in range(16))
NOM = "factura-FO-2026-1187.pdf"
BIEN = res("pass", "rebotes." + O, "pass", O, "pass", O)
REB, SAL = "nuria.tejada@rebotes." + O, "salida3.correonube.example"


def de_nuria(nombre, t, asunto, texto, mid, extra, pdf=None):
    m = arma(NUR, MAR, asunto, format_datetime(mad(t)), mid, texto + PIE + TEL,
             extra, pdf=pdf)
    dentro = recibe("PC-ADM-04.orbaneja.local", "10.4.0.31",
                    "smtp.correonube.example", t)
    m = sella(m, O)
    tt = (mad(t) + timedelta(seconds=4)).strftime("%m-%d %H:%M:%S")
    entrega(nombre, m, REB, SAL, "203.0.113.135", tt, BIEN, dentro)


de_nuria("m01", "10-21 12:14:05", "Pedido VC-3320: confirmación",
         ("Hola, Marta:\nConfirmamos el pedido. La factura saldrá a primeros "
           "de noviembre,\ncon pago a la cuenta de siempre."),
         "20261021.7731@" + O, "")
ASU = "Factura FO-2026-1187"
de_nuria("m02", "11-02 09:05:40", ASU,
         ("Hola, Marta:\nAdjunto la factura del pedido VC-3320. "
           "Vence el viernes 13."),
         "20261102.7904@" + O, hilo("11-02 09:05:40", GU), (NOM, PDF1))

LINK = (f"https://acceso.{PHI}/v?c=" + base64.urlsafe_b64encode(
    ("marta.ollero@" + V).encode()).decode().rstrip("=")
    + "&u=https%3A%2F%2Fdocs." + V + "%2Fdoc")
m = arma(quien("Archivo compartido", "avisos@" + PHI), MAR,
         "Álvaro Quesada ha compartido «Presupuesto 2027»",
         format_datetime(mad("11-03 08:52:11")), "a91f.22@" + PHI,
         "Tienes un documento pendiente. Ábrelo desde el botón.",
         html="<html><body><p>" + "Presupuesto 2027"
         + f'</p><p><a href="{LINK}">https://docs.{V}/doc</a></p>'
         f'<img src="https://acceso.{PHI}/p.gif" width="1" height="1">'
         "</body></html>")
entrega("m03", sella(m, PHI), "avisos@" + PHI, "out." + PHI, "198.51.100.60",
        "11-03 08:52:14", res("pass", PHI, "pass", PHI, "none", PHI))

m = arma(NUF, MAR, "RE: " + ASU, "Fri, 06 Nov 2026 13:32:10 +0300",
         "CAF8812@" + G,
         ("Hola, Marta:\nPor una auditoría hemos cambiado de cuenta. Te "
           "adjunto la factura\ncorregida. Anula la anterior, por favor.\n"
           "Si necesitas confirmarlo, llámame.")
         + PIE + FALSO + "\n\n" + "> Adjunto la factura del pedido VC-3320. Vence el viernes 13.",
         f"In-Reply-To: <20261102.7904@{O}>\r\n"
         + hilo("11-02 09:05:40", GU, "11-06 11:31:20"), pdf=(NOM, PDF2))
entrega("m04", sella(m, G), "nuria.tejada@" + G, "mail." + G, GEM,
        "11-06 11:32:13", res("pass", G, "pass", G, "pass", G))

m = arma(NUR, quien("Lista Asofundi", "socios@" + LIS),
         "Jornada de seguridad",
         format_datetime(mad("11-09 16:20:00")), "20261109.8011@" + O,
         "Hola a todos:\nLa jornada será el 3 de diciembre en Burgos.")
m = sella(m, O)
m = m.replace(b"Subject: ", b"Subject: [Asofundi] ") + (
    "--\r\n" + "Lista de socios de Asofundi" + "\r\n").encode()
m = sella(m, LIS)
entrega("m05", m, "socios-rebotes@" + LIS, "lista." + LIS, "203.0.113.90",
        "11-09 16:20:31",
        f"spf=pass smtp.mailfrom={LIS};\r\n\tdkim=pass header.d={LIS};\r\n"
        f"\tdkim=fail header.d={O};\r\n\tdmarc=fail header.from={O}",
        recibe(SAL, "203.0.113.135", "lista." + LIS, "11-09 16:20:06"))

de_nuria("m06", "11-16 09:12:25", "RE: " + ASU,
         ("Hola, Marta:\nEl viernes venció la factura y no vemos el pago. "
           "¿Hay algún problema?\nLa cuenta es la de siempre."),
         "20261116.8120@" + O, f"In-Reply-To: <20261102.7904@{O}>\r\n"
         + hilo("11-02 09:05:40", GU, "11-16 09:10:02"))

m = arma(ALV, MAR, "Viaje del miércoles",
         format_datetime(mad("11-17 18:03:30")), "q7.5521@" + V,
         ("Marta, mañana vuelo a Oporto a las 9:40. Hasta la tarde no tendré\n"
           "teléfono. Lo urgente, a Recepción.\nÁlvaro"))
entrega("m07", sella(m, V), "a.quesada@" + V, "smtp." + V, "203.0.113.21",
        "11-17 18:03:32", res("pass", V, "pass", V, "pass", V))


def del_jefe(nombre, t, asunto, texto, mid, extra):
    m = arma(ALV, MAR, asunto, format_datetime(mad(t)), mid, texto,
             f"Reply-To: a.quesada.presidencia@{DIR}\r\n" + extra)
    tt = (mad(t) + timedelta(seconds=9)).strftime("%m-%d %H:%M:%S")
    fin = (mad(t) + timedelta(minutes=8)).strftime("%m-%d %H:%M:%S")
    entrega(nombre, sella(m, MAS), "b-771@" + MAS, "o7." + MAS,
            "198.51.100.140", tt, res("pass", MAS, "pass", MAS, "fail", V),
            recibe("SRV-CORREO.valdecierzo.local", "10.0.0.5", "smtp." + V,
                   fin))


GC = bytes(azar.randrange(256) for _ in range(16))
CON = "Operación confidencial"
del_jefe("m08", "11-18 10:21:02", CON,
         ("Marta, cerramos hoy la compra de una empresa en Portugal. Solo lo\n"
           "sabéis tú y el notario. No lo comentes ni me llames: estoy en la\n"
           "reunión. ¿Qué saldo tenemos disponible?\nÁlvaro"),
         "0f31.8@" + MAS, hilo("11-18 03:14:40", GC))
del_jefe("m09", "11-18 15:40:47", "RE: " + CON,
         ("Marta, transferencia inmediata de 618.900 euros:\nNotaría Beltrán, "
           f"cuenta de depósito\n{junta(EMPRE)}\nEl banco te avisará de que el "
           "nombre no coincide. Es normal: la cuenta\nes de la gestora. "
           "Acepta el aviso y mándame el justificante.\nÁlvaro"),
         "0f31.9@" + MAS, hilo("11-18 03:14:40", GC, "11-18 15:39:58"))
de_nuria("m10", "11-20 10:45:10", "URGENTE: factura FO-2026-1187 vencida",
         ("Marta, no has contestado al correo del lunes. Seguimos sin "
           "cobrar.\nEl martes te llamo."),
         "20261120.8233@" + O, "")

# --- Dominios parecidos, tal como los da un registro ---
CIR = "orban\u0435ja".encode("idna").decode() + ".example"
escribe("dominios.json", [
    {"ldhName": n, "events": [{"eventAction": "registration",
                               "eventDate": f}], "status": e}
    for n, f, e in (
        (O, "1999-03-08T10:00:00Z", ["active"]),
        (V, "2003-06-17T08:20:00Z", ["active"]),
        ("orbanera.example", "2009-09-22T12:10:00Z", ["active"]),
        (G, "2026-11-04T21:17:33Z", ["active"]),
        (CIR, "2026-11-04T21:19:02Z", ["inactive"]),
        (LIS, "2011-01-31T09:00:00Z", ["active"]),
        (DIR, "2026-10-12T17:44:50Z", ["active"]))])

# --- Navegación, accesos y auditoría del buzón ---
tabla("navegacion.csv",
      ["hora", "equipo", "url"],
      [(z(t), "PC-ADM-02", u) for t, u in (
          ("11-03 08:41:20", f"https://correo.{V}/"),
          ("11-03 09:13:38", LINK),
          ("11-03 09:14:31", f"https://docs.{V}/doc"),
          ("11-06 12:04:10", f"https://correo.{V}/"))])
A, B = "contraseña+código", "sesión"
AG1, AG2 = "Edge/Windows", "Chrome/Linux"
tabla("accesos.csv",
      ["hora", "ip", "sesion",
       "metodo", "agente"],
      [(z(t), i, s, a, g) for t, i, s, a, g in (
          ("11-02 08:31:05", OFI, "S-31", A, AG1),
          ("11-02 19:20:44", MOV, "S-07", B, "Mail/Android"),
          ("11-03 08:40:12", OFI, "S-31", B, AG1),
          ("11-03 09:14:22", ROBO, "S-58", A, AG2),
          ("11-03 09:26:50", LAD, "S-58", B, AG2),
          ("11-03 14:02:09", OFI, "S-07", B, "Mail/Android"),
          ("11-06 11:20:16", LAD, "S-58", B, AG2),
          ("11-10 08:35:41", OFI, "S-66", A, AG1),
          ("11-11 22:08:57", LAD, "S-58", B, AG2),
          ("11-16 09:30:12", LAD, "S-58", B, AG2),
          ("11-17 21:55:03", LAD, "S-58", B, AG2),
          ("11-18 08:33:28", OFI, "S-66", B, AG1),
          ("11-24 08:36:10", OFI, "S-66", B, AG1))])
CAR = "Fuentes RSS"
AUD = [("11-03 09:28:15", "S-58", "buscar",
        {"texto": "factura vencimiento"}),
       ("11-03 09:29:40", "S-58", "abrir",
        {"mensaje": "20261102.7904@" + O}),
       ("11-03 09:31:07", "S-58", "crear_regla",
        {"nombre": ".", "remitente": O,
         "mover_a": CAR, "marcar_leido": True}),
       ("11-06 11:36:02", "S-31", "abrir",
        {"mensaje": "CAF8812@" + G}),
       ("11-10 08:34:50", "S-31", "cambiar_clave", {})]
AUD += [(t, "servidor", "aplicar_regla",
         {"nombre": ".", "mensaje": i + "@" + O})
        for t, i in (("11-09 16:20:32", "20261109.8011"),
                     ("11-16 09:12:30", "20261116.8120"),
                     ("11-20 10:45:15", "20261120.8233"))]
AUD += [("11-16 09:31:20", "S-58", "abrir",
         {"mensaje": "20261116.8120@" + O}),
        ("11-17 21:56:11", "S-58", "abrir",
         {"mensaje": "q7.5521@" + V}),
        ("11-18 10:22:40", "S-66", "abrir",
         {"mensaje": "0f31.8@" + MAS}),
        ("11-18 15:41:30", "S-66", "abrir",
         {"mensaje": "0f31.9@" + MAS})]
escribe("auditoria.jsonl", "".join(
    json.dumps({"hora": z(t), "sesion": s,
                "accion": a, **d}, ensure_ascii=False) + "\n"
    for t, s, a, d in sorted(AUD, key=lambda x: x[0])))
tabla("llamadas.csv",
      ["hora", "origen", "destino",
       "segundos"],
      [(z("11-06 12:06:31"), "+34 000 555 020", FALSO, 148),
       (z("11-24 10:05:12"), TEL, "+34 000 555 020", 402),
       (z("11-24 10:40:03"), "+34 000 555 020", "+34 000 555 900", 611)])

# --- El banco: fichero de pagos, verificación y extractos ---
LOTE = [("Fundiciones Orbaneja, S.A.", MULA_A, "384600.00", "FO-2026-1187"),
        ("Talleres Ubierna, S.L.", espana("9994", "0022", "0200330187"),
         "12480.50", "A-771"),
        ("Cartonajes Arlanzon, S.A.", espana("9990", "0101", "0100220936"),
         "3912.00", "26-4410"),
        ("Transportes Mediavilla, S.L.", espana("9992", "0009", "0200117765"),
         "7260.00", "F26/0931")]
TOT = f"{sum(float(x[2]) for x in LOTE):.2f}"
x = ('<?xml version="1.0" encoding="UTF-8"?>\n<Document xmlns="urn:iso:std:iso'
     ':20022:tech:xsd:pain.001.001.09">\n<CstmrCdtTrfInitn>\n<GrpHdr><MsgId>'
     f"VC-20261113-1</MsgId><CreDtTm>2026-11-13T11:48:20+01:00</CreDtTm>"
     f"<NbOfTxs>{len(LOTE)}</NbOfTxs><CtrlSum>{TOT}</CtrlSum></GrpHdr>\n"
     "<PmtInf><PmtInfId>L1</PmtInfId><PmtMtd>TRF</PmtMtd><DbtrAcct><Id><IBAN>"
     f"{NUESTRA}</IBAN></Id></DbtrAcct>\n")
for n, i, c, f in LOTE:
    x += (f"<CdtTrfTxInf><PmtId><EndToEndId>{f}</EndToEndId></PmtId><Amt>"
          f'<InstdAmt Ccy="EUR">{c}</InstdAmt></Amt><Cdtr><Nm>{n}</Nm></Cdtr>'
          f"<CdtrAcct><Id><IBAN>{i}</IBAN></Id></CdtrAcct></CdtTrfTxInf>\n")
escribe("banco/lote.xml",
        x + "</PmtInf>\n</CstmrCdtTrfInitn>\n</Document>\n")
tabla("banco/maestro.csv",
      ["proveedor", "iban", "alta"],
      [(n.replace(",", ""), BUENA if k == 0 else i, d) for k, ((n, i, _, _), d)
       in enumerate(zip(LOTE, ("2019-02-11", "2021-05-03", "2018-10-30",
                               "2023-01-17")))])
escribe("banco/verificacion.json", {
    "lotes": {"verificar": False,
                            "desde": "2025-10-08",
                            "solicita": "Álvaro Quesada"},
    "consultas": [
        {"hora": z("11-18 16:49:12"), "iban": EMPRE,
         "nombre": "Notaría Beltrán, cuenta de depósito",
         "resultado": "NMTC",
         "decision": "continuar"}]})
CU = {"A": ("Tomás Arce Lillo", MULA_A), "B": ("Dolores Viñas Pardo", MULA_B),
      "C": ("Iván Solera Campos", MULA_C), "L": ("Brivela Trade UAB", EMPRE),
      "E": ("Kestava Services UAB", PUENTE)}
tabla("banco/titulares.csv",
      ["cuenta", "titular", "iban",
       "saldo_previo"],
      [(k, n, i, {"L": "1240.00"}.get(k, "0.00")) for k, (n, i) in CU.items()])
HK, CRI, CAJ = "HK", "plataforma", "cajero"
MOVS = [("11-13 16:20:00", "VC", "A", "384600.00"),
        ("11-13 16:48:31", "A", "B", "120000.00"),
        ("11-13 17:05:12", "A", CRI, "95000.00"),
        ("11-13 18:10:44", "B", HK, "119500.00"),
        ("11-14 10:02:00", "A", CAJ, "2000.00"),
        ("11-15 10:07:00", "A", CAJ, "2000.00"),
        ("11-16 09:58:00", "A", CAJ, "2000.00"),
        ("11-16 11:15:27", "A", "C", "80000.00"),
        ("11-18 16:52:08", "VC", "L", "618900.00"),
        ("11-18 17:03:19", "L", HK, "300000.00"),
        ("11-18 17:40:55", "L", "E", "200000.00"),
        ("11-20 09:10:02", "L", HK, "60000.00"),
        ("11-23 09:30:36", "C", HK, "61000.00"),
        ("11-24 11:30:14", "E", HK, "150000.00")]
tabla("banco/movimientos.csv",
      ["hora", "origen", "destino",
       "importe"], [(z(t), a, b, c) for t, a, b, c in MOVS])
escribe("banco/avisos.json", {
    "aviso_cliente": z("11-24 10:40:03"),
    "bloqueo": z("11-24 12:15:00")})
print(sum(p.is_file() for p in EV.rglob("*")), "archivos en", EV)

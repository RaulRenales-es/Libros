# Generates the Lacre case file. IT CONTAINS THE SOLUTION.
# People, companies, banks, domains, accounts and amounts are invented.
import base64, hashlib, json, random, shutil
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
from mailsig import *

EV = Path("evidence")
shutil.rmtree(EV, ignore_errors=True)
rng = random.Random(1907)
UTC = timezone.utc
V, O, G = "valdecierzo.example", "orbaneja.example", "orbaneia.example"
LIS, PHI = "asofundi.example", "archivo-seguro.example"
MAS, DIR = "envios-masivos.example", "correo-directo.example"
MX = "mx." + V
OFFICE, MOBILE = "203.0.113.20", "203.0.113.201"
PROXY, THIEF, TWIN = "198.51.100.77", "192.0.2.140", "198.51.100.45"


def write(name, c):
    p = EV / name
    p.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(c, (str, bytes)):
        c = json.dumps(c, indent=1, ensure_ascii=False) + "\n"
    p.write_bytes(c if isinstance(c, bytes) else c.encode("utf-8"))


def table(name, fields, rows):
    t = "\n".join(",".join(map(str, f)) for f in [fields] + rows)
    write(name, t + "\n")


def madrid(t):
    # Madrid time to UTC. Summer time ended on 25 October
    d = datetime.strptime("2026-" + t, "%Y-%m-%d %H:%M:%S")
    h = 2 if d < datetime(2026, 10, 25, 3) else 1
    return d.replace(tzinfo=timezone(timedelta(hours=h)))


def z(t):
    return madrid(t).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


# --- RSA keys of each domain, always the same ---
SIEVE = [p for p in range(3, 2000, 2)
         if all(p % q for q in range(3, int(p ** .5) + 1, 2))]


def prime():
    while True:
        n = rng.getrandbits(1024) | 3 << 1022 | 1
        if all(n % p for p in SIEVE) and n % 65537 != 1 \
                and pow(2, n - 1, n) == 1:
            return n


KEYS, ZONE = {}, {}
for dom, sel in ((O, "s2026"), (G, "mail"), (V, "v1"), (LIS, "lista"),
                 (PHI, "k1"), (MAS, "k1")):
    p, q = prime(), prime()
    KEYS[dom] = (sel, p * q, pow(65537, -1, (p - 1) * (q - 1)))
    ZONE[f"{sel}._domainkey.{dom}"] = ("v=DKIM1; k=rsa; p="
                                       + public(p * q).decode())
ZONE.update({
    O: "v=spf1 ip4:203.0.113.64/28 -all",
    "rebotes." + O: "v=spf1 include:_spf.correonube.example -all",
    "_spf.correonube.example": "v=spf1 ip4:203.0.113.128/27 ~all",
    "_dmarc." + O: "v=DMARC1; p=reject; rua=mailto:dmarc@" + O,
    G: f"v=spf1 ip4:{TWIN} -all", "_dmarc." + G: "v=DMARC1; p=reject",
    V: "v=spf1 ip4:203.0.113.16/28 -all", "_dmarc." + V: "v=DMARC1; p=none",
    LIS: "v=spf1 ip4:203.0.113.90 -all", "_dmarc." + LIS: "v=DMARC1; p=none",
    PHI: "v=spf1 ip4:198.51.100.60 -all",
    MAS: "v=spf1 ip4:198.51.100.128/26 -all"})
write("dns.json", {
    "queried": "2026-11-25T09:30:00Z",
    "note": "Matches the November history",
    "records": dict(sorted(ZONE.items()))})


def seal(msg, dom):
    sel, n, d = KEYS[dom]
    hdrs, body = split(msg)
    have = {c[0].lower() for c in hdrs}
    hs = [h for h in ("from", "to", "subject", "date", "message-id",
                      "in-reply-to", "reply-to") if h.encode() in have]
    v = (f" v=1; a=rsa-sha256; c=relaxed/relaxed; d={dom}; s={sel};\r\n"
         f"\th={':'.join(hs)};\r\n\tbh={body_hash(body)};\r\n\tb=")
    s = pow(padding(to_sign(hdrs, v.encode()), 256), d, n)
    b = base64.b64encode(s.to_bytes(256, "big")).decode()
    b = "\r\n\t ".join(b[i:i + 64] for i in range(0, len(b), 64))
    return b"DKIM-Signature:" + v.encode() + b.encode() + b"\r\n" + msg


def word(t):
    if t.isascii():
        return t
    return "=?utf-8?B?" + base64.b64encode(t.encode()).decode() + "?="


def who(name, addr):
    return f"{word(name)} <{addr}>"


def received(frm, ip, by, t):
    f = format_datetime(madrid(t))
    return f"Received: from {frm} ({frm} [{ip}])\r\n\tby {by} with ESMTPS;" \
           f"\r\n\t{f}\r\n"


MAR = who("Marta Ollero", "marta.ollero@" + V)
NUR = who("Nuria Tejada", "nuria.tejada@" + O)
NUF = who("Nuria Tejada", "nuria.tejada@" + G)
ALV = who("Álvaro Quesada", "a.quesada@" + V)


def thread(t, guid, *replies):
    # Thread-Index: five bytes of time, a GUID and five per reply
    start = datetime(1601, 1, 1, tzinfo=UTC)

    def ft(x):
        return int((madrid(x) - start).total_seconds()) * 10**7
    b = b"\1" + (ft(t) >> 24).to_bytes(5, "big") + guid
    base = ft(t) >> 24 << 24
    for r in replies:
        b += ((ft(r) - base) >> 18).to_bytes(4, "big")
        b += bytes([rng.randrange(256)])
    return "Thread-Index: " + base64.b64encode(b).decode() + "\r\n"


def build(frm, to_, subject, when, mid, text, extra="", html=None, pdf=None):
    c = f"From: {frm}\r\nTo: {to_}\r\nSubject: {word(subject)}\r\n" \
        f"Date: {when}\r\nMessage-ID: <{mid}>\r\n{extra}MIME-Version: 1.0\r\n"
    tp = "Content-Type: text/plain; charset=utf-8\r\n" \
         "Content-Transfer-Encoding: 8bit\r\n\r\n"
    text = text.replace("\n", "\r\n") + "\r\n"
    if not (html or pdf):
        return (c + tp + text).encode()
    bound = "=_" + hashlib.sha256(mid.encode()).hexdigest()[:16]
    kind = "mixed" if pdf else "alternative"
    c += f'Content-Type: multipart/{kind}; boundary="{bound}"\r\n\r\n' \
         f"--{bound}\r\n{tp}{text}--{bound}\r\n"
    if html:
        c += tp.replace("plain", "html") + html + "\r\n"
    else:
        b = base64.b64encode(pdf[1]).decode()
        b = "\r\n".join(b[i:i + 76] for i in range(0, len(b), 76))
        c += f'Content-Type: application/pdf; name="{pdf[0]}"\r\n' \
             "Content-Disposition: attachment; " \
             f'filename="{pdf[0]}"\r\n' \
             f"Content-Transfer-Encoding: base64\r\n\r\n{b}\r\n"
    return (c + f"--{bound}--\r\n").encode()


def deliver(name, msg, envelope, frm, ip, t, res, below=""):
    a = (f"Return-Path: <{envelope}>\r\n" + received(frm, ip, MX, t)
         + f"Authentication-Results: {MX};\r\n\t" + res + "\r\n" + below)
    write(f"{'mail'}/{name}.eml", a.encode() + msg)


def res(s, sd, k, kd, d, dd):
    return (f"spf={s} smtp.mailfrom={sd};\r\n\tdkim={k} header.d={kd};"
            f"\r\n\tdmarc={d} header.from={dd}")


# --- Bank accounts, with correct check digits ---
def iban(pais, bban):
    n = "".join(str(int(c, 36)) for c in bban + pais + "00")
    return f"{pais}{98 - int(n) % 97:02d}{bban}"


def spain(ints, suc, acct):
    def dc(x):
        r = 11 - sum(int(a) * 2**i for i, a in enumerate(x)) % 11
        return str({10: 1, 11: 0}.get(r, r))
    return iban("ES", ints + suc + dc("00" + ints + suc) + dc(acct) + acct)


GOOD = spain("9990", "0412", "0200118745")
MULE_A = spain("9991", "0077", "0300562218")
MULE_B = spain("9992", "0105", "0100983310")
MULE_C = spain("9991", "0031", "0300771904")
COMPANY = iban("LT", "9990000011827364")
BRIDGE = iban("LT", "9990100045501287")
OWN = spain("9993", "0001", "0200004471")


def group(i):
    return " ".join(i[k:k + 4] for k in range(0, len(i), 4))


# --- The invoice: the original, and an edit added at the end ---
def sheet(acct):
    rows = ("FUNDICIONES ORBANEJA, S.A.",
             "Invoice FO-2026-1187",
             "Customer: Hidraulica Valdecierzo, S.L.",
             "Pump casings, order VC-3320",
             "Total: 384,600.00 EUR",
             "Due: 13-11-2026",
             "IBAN: " + acct)
    t = "BT /F1 12 Tf 60 760 Td 22 TL\n"
    return (t + "".join(f"({x}) Tj T*\n" for x in rows) + "ET").encode()


def obj(n, c):
    return f"{n} 0 obj\n".encode() + c + b"\nendobj\n"


def info(prog, key, t):
    f = madrid(t).strftime("D:%Y%m%d%H%M%S") + "+01'00'"
    return f"<< /Producer ({prog}) /{key} ({f}) >>".encode()


def stream(c):
    return f"<< /Length {len(c)} >>\nstream\n".encode() + c + b"\nendstream"


def tail(pos, start, before=None):
    x = "xref\n" + ("0 1\n0000000000 65535 f \n" if before is None else "")
    for n, p in sorted(pos.items()):
        x += f"{n} 1\n{p:010d} 00000 n \n"
    prev = "" if before is None else f" /Prev {before}"
    return (x + f"trailer\n<< /Size 7 /Root 1 0 R /Info 6 0 R{prev} >>\n"
            f"startxref\n{start}\n%%EOF\n").encode()


def original_pdf():
    b, pos = b"%PDF-1.4\n", {}
    for n, c in enumerate((
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            stream(sheet(group(GOOD))),
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            info("Gestion Orbaneja 8.2", "CreationDate", "11-02 08:58:12")),
            1):
        pos[n] = len(b)
        b += obj(n, c)
    return b + tail(pos, len(b)), len(b)


PDF1, XREF = original_pdf()
pos, PDF2 = {}, PDF1
for n, c in ((4, stream(sheet(group(MULE_A)))),
             (6, info("PDF Retouch 5", "ModDate", "11-05 23:41:07"))):
    pos[n] = len(PDF2)
    PDF2 += obj(n, c)
PDF2 += tail(pos, len(PDF2), XREF)

# --- The emails ---
TEL = "+34 000 555 118"
FAKE = "+34 000 555 142"
FOOT = "\n\nNuria Tejada\nFundiciones Orbaneja, S.A.\nTel. "
GU = bytes(rng.randrange(256) for _ in range(16))
FILE = "invoice-FO-2026-1187.pdf"
OKAY = res("pass", "rebotes." + O, "pass", O, "pass", O)
REB, SAL = "nuria.tejada@rebotes." + O, "salida3.correonube.example"


def from_nuria(name, t, subject, text, mid, extra, pdf=None):
    m = build(NUR, MAR, subject, format_datetime(madrid(t)), mid, text + FOOT + TEL,
             extra, pdf=pdf)
    inside = received("PC-ADM-04.orbaneja.local", "10.4.0.31",
                    "smtp.correonube.example", t)
    m = seal(m, O)
    tt = (madrid(t) + timedelta(seconds=4)).strftime("%m-%d %H:%M:%S")
    deliver(name, m, REB, SAL, "203.0.113.135", tt, OKAY, inside)


from_nuria("m01", "10-21 12:14:05", "Order VC-3320: confirmation",
         ("Hello Marta,\nWe confirm the order. The invoice will go out in "
           "early November,\npayable to the usual account."),
         "20261021.7731@" + O, "")
SUBJ = "Invoice FO-2026-1187"
from_nuria("m02", "11-02 09:05:40", SUBJ,
         ("Hello Marta,\nI attach the invoice for order VC-3320. "
           "It is due on Friday the 13th."),
         "20261102.7904@" + O, thread("11-02 09:05:40", GU), (FILE, PDF1))

LINK = (f"https://acceso.{PHI}/v?c=" + base64.urlsafe_b64encode(
    ("marta.ollero@" + V).encode()).decode().rstrip("=")
    + "&u=https%3A%2F%2Fdocs." + V + "%2Fdoc")
m = build(who("Shared file", "avisos@" + PHI), MAR,
         "Álvaro Quesada has shared \"2027 Budget\"",
         format_datetime(madrid("11-03 08:52:11")), "a91f.22@" + PHI,
         "You have a document waiting. Open it from the button.",
         html="<html><body><p>" + "2027 Budget"
         + f'</p><p><a href="{LINK}">https://docs.{V}/doc</a></p>'
         f'<img src="https://acceso.{PHI}/p.gif" width="1" height="1">'
         "</body></html>")
deliver("m03", seal(m, PHI), "avisos@" + PHI, "out." + PHI, "198.51.100.60",
        "11-03 08:52:14", res("pass", PHI, "pass", PHI, "none", PHI))

m = build(NUF, MAR, "RE: " + SUBJ, "Fri, 06 Nov 2026 13:32:10 +0300",
         "CAF8812@" + G,
         ("Hello Marta,\nBecause of an audit we have changed accounts. I "
           "attach the corrected\ninvoice. Please cancel the previous one.\n"
           "If you need to confirm it, call me.")
         + FOOT + FAKE + "\n\n" + ("> I attach the invoice for order "
                                   "VC-3320. It is due on Friday the "
                                   "13th."),
         f"In-Reply-To: <20261102.7904@{O}>\r\n"
         + thread("11-02 09:05:40", GU, "11-06 11:31:20"), pdf=(FILE, PDF2))
deliver("m04", seal(m, G), "nuria.tejada@" + G, "mail." + G, TWIN,
        "11-06 11:32:13", res("pass", G, "pass", G, "pass", G))

m = build(NUR, who("Lista Asofundi", "socios@" + LIS),
         "Safety day",
         format_datetime(madrid("11-09 16:20:00")), "20261109.8011@" + O,
         "Hello everyone,\nThe safety day will be on 3 December in Burgos.")
m = seal(m, O)
m = m.replace(b"Subject: ", b"Subject: [Asofundi] ") + (
    "--\r\n" + "Asofundi members' list" + "\r\n").encode()
m = seal(m, LIS)
deliver("m05", m, "socios-rebotes@" + LIS, "lista." + LIS, "203.0.113.90",
        "11-09 16:20:31",
        f"spf=pass smtp.mailfrom={LIS};\r\n\tdkim=pass header.d={LIS};\r\n"
        f"\tdkim=fail header.d={O};\r\n\tdmarc=fail header.from={O}",
        received(SAL, "203.0.113.135", "lista." + LIS, "11-09 16:20:06"))

from_nuria("m06", "11-16 09:12:25", "RE: " + SUBJ,
         ("Hello Marta,\nThe invoice fell due on Friday and we do not see "
           "the payment.\nIs there a problem? The account is the usual one."),
         "20261116.8120@" + O, f"In-Reply-To: <20261102.7904@{O}>\r\n"
         + thread("11-02 09:05:40", GU, "11-16 09:10:02"))

m = build(ALV, MAR, "Wednesday's trip",
         format_datetime(madrid("11-17 18:03:30")), "q7.5521@" + V,
         ("Marta, tomorrow I fly to Porto at 9:40. I will have no phone\n"
           "until the afternoon. Anything urgent, to Reception.\nÁlvaro"))
deliver("m07", seal(m, V), "a.quesada@" + V, "smtp." + V, "203.0.113.21",
        "11-17 18:03:32", res("pass", V, "pass", V, "pass", V))


def from_boss(name, t, subject, text, mid, extra):
    m = build(ALV, MAR, subject, format_datetime(madrid(t)), mid, text,
             f"Reply-To: a.quesada.presidencia@{DIR}\r\n" + extra)
    tt = (madrid(t) + timedelta(seconds=9)).strftime("%m-%d %H:%M:%S")
    end = (madrid(t) + timedelta(minutes=8)).strftime("%m-%d %H:%M:%S")
    deliver(name, seal(m, MAS), "b-771@" + MAS, "o7." + MAS,
            "198.51.100.140", tt, res("pass", MAS, "pass", MAS, "fail", V),
            received("SRV-CORREO.valdecierzo.local", "10.0.0.5", "smtp." + V,
                   end))


GC = bytes(rng.randrange(256) for _ in range(16))
CONF = "Confidential transaction"
from_boss("m08", "11-18 10:21:02", CONF,
         ("Marta, today we close the purchase of a company in Portugal. Only\n"
           "you and the notary know. Do not mention it or call me: I am in\n"
           "the meeting. What balance do we have available?\nÁlvaro"),
         "0f31.8@" + MAS, thread("11-18 03:14:40", GC))
from_boss("m09", "11-18 15:40:47", "RE: " + CONF,
         ("Marta, instant transfer of 618,900 euros:\nBeltrán Notary, "
           f"deposit account\n{group(COMPANY)}\nThe bank will warn you that the "
           "name does not match. That is normal: the\naccount belongs to the "
           "management firm. Accept the warning and send me\nthe receipt.\n"
           "Álvaro"),
         "0f31.9@" + MAS, thread("11-18 03:14:40", GC, "11-18 15:39:58"))
from_nuria("m10", "11-20 10:45:10", "URGENT: invoice FO-2026-1187 overdue",
         ("Marta, you have not answered Monday's email. We still have not "
           "been\npaid. I will call you on Tuesday."),
         "20261120.8233@" + O, "")

# --- Similar domains, as a registry returns them ---
CYR = "orban\u0435ja".encode("idna").decode() + ".example"
write("domains.json", [
    {"ldhName": n, "events": [{"eventAction": "registration",
                               "eventDate": f}], "status": e}
    for n, f, e in (
        (O, "1999-03-08T10:00:00Z", ["active"]),
        (V, "2003-06-17T08:20:00Z", ["active"]),
        ("orbanera.example", "2009-09-22T12:10:00Z", ["active"]),
        (G, "2026-11-04T21:17:33Z", ["active"]),
        (CYR, "2026-11-04T21:19:02Z", ["inactive"]),
        (LIS, "2011-01-31T09:00:00Z", ["active"]),
        (DIR, "2026-10-12T17:44:50Z", ["active"]))])

# --- Browsing, sign-ins and mailbox audit ---
table("browsing.csv",
      ["time", "computer", "url"],
      [(z(t), "PC-ADM-02", u) for t, u in (
          ("11-03 08:41:20", f"https://correo.{V}/"),
          ("11-03 09:13:38", LINK),
          ("11-03 09:14:31", f"https://docs.{V}/doc"),
          ("11-06 12:04:10", f"https://correo.{V}/"))])
A, B = "password+code", "session"
AG1, AG2 = "Edge/Windows", "Chrome/Linux"
table("signins.csv",
      ["time", "ip", "session",
       "method", "agent"],
      [(z(t), i, s, a, g) for t, i, s, a, g in (
          ("11-02 08:31:05", OFFICE, "S-31", A, AG1),
          ("11-02 19:20:44", MOBILE, "S-07", B, "Mail/Android"),
          ("11-03 08:40:12", OFFICE, "S-31", B, AG1),
          ("11-03 09:14:22", PROXY, "S-58", A, AG2),
          ("11-03 09:26:50", THIEF, "S-58", B, AG2),
          ("11-03 14:02:09", OFFICE, "S-07", B, "Mail/Android"),
          ("11-06 11:20:16", THIEF, "S-58", B, AG2),
          ("11-10 08:35:41", OFFICE, "S-66", A, AG1),
          ("11-11 22:08:57", THIEF, "S-58", B, AG2),
          ("11-16 09:30:12", THIEF, "S-58", B, AG2),
          ("11-17 21:55:03", THIEF, "S-58", B, AG2),
          ("11-18 08:33:28", OFFICE, "S-66", B, AG1),
          ("11-24 08:36:10", OFFICE, "S-66", B, AG1))])
FOLDER = "RSS Feeds"
AUD = [("11-03 09:28:15", "S-58", "search",
        {"text": "invoice due"}),
       ("11-03 09:29:40", "S-58", "open",
        {"message": "20261102.7904@" + O}),
       ("11-03 09:31:07", "S-58", "create_rule",
        {"name": ".", "sender": O,
         "move_to": FOLDER, "mark_read": True}),
       ("11-06 11:36:02", "S-31", "open",
        {"message": "CAF8812@" + G}),
       ("11-10 08:34:50", "S-31", "change_password", {})]
AUD += [(t, "server", "apply_rule",
         {"name": ".", "message": i + "@" + O})
        for t, i in (("11-09 16:20:32", "20261109.8011"),
                     ("11-16 09:12:30", "20261116.8120"),
                     ("11-20 10:45:15", "20261120.8233"))]
AUD += [("11-16 09:31:20", "S-58", "open",
         {"message": "20261116.8120@" + O}),
        ("11-17 21:56:11", "S-58", "open",
         {"message": "q7.5521@" + V}),
        ("11-18 10:22:40", "S-66", "open",
         {"message": "0f31.8@" + MAS}),
        ("11-18 15:41:30", "S-66", "open",
         {"message": "0f31.9@" + MAS})]
write("audit.jsonl", "".join(
    json.dumps({"time": z(t), "session": s,
                "action": a, **d}, ensure_ascii=False) + "\n"
    for t, s, a, d in sorted(AUD, key=lambda x: x[0])))
table("calls.csv",
      ["time", "from", "to",
       "seconds"],
      [(z("11-06 12:06:31"), "+34 000 555 020", FAKE, 148),
       (z("11-24 10:05:12"), TEL, "+34 000 555 020", 402),
       (z("11-24 10:40:03"), "+34 000 555 020", "+34 000 555 900", 611)])

# --- The bank: payment file, verification and statements ---
BATCH = [("Fundiciones Orbaneja, S.A.", MULE_A, "384600.00", "FO-2026-1187"),
        ("Talleres Ubierna, S.L.", spain("9994", "0022", "0200330187"),
         "12480.50", "A-771"),
        ("Cartonajes Arlanzon, S.A.", spain("9990", "0101", "0100220936"),
         "3912.00", "26-4410"),
        ("Transportes Mediavilla, S.L.", spain("9992", "0009", "0200117765"),
         "7260.00", "F26/0931")]
TOT = f"{sum(float(x[2]) for x in BATCH):.2f}"
x = ('<?xml version="1.0" encoding="UTF-8"?>\n<Document xmlns="urn:iso:std:iso'
     ':20022:tech:xsd:pain.001.001.09">\n<CstmrCdtTrfInitn>\n<GrpHdr><MsgId>'
     f"VC-20261113-1</MsgId><CreDtTm>2026-11-13T11:48:20+01:00</CreDtTm>"
     f"<NbOfTxs>{len(BATCH)}</NbOfTxs><CtrlSum>{TOT}</CtrlSum></GrpHdr>\n"
     "<PmtInf><PmtInfId>L1</PmtInfId><PmtMtd>TRF</PmtMtd><DbtrAcct><Id><IBAN>"
     f"{OWN}</IBAN></Id></DbtrAcct>\n")
for n, i, c, f in BATCH:
    x += (f"<CdtTrfTxInf><PmtId><EndToEndId>{f}</EndToEndId></PmtId><Amt>"
          f'<InstdAmt Ccy="EUR">{c}</InstdAmt></Amt><Cdtr><Nm>{n}</Nm></Cdtr>'
          f"<CdtrAcct><Id><IBAN>{i}</IBAN></Id></CdtrAcct></CdtTrfTxInf>\n")
write("bank/batch.xml",
        x + "</PmtInf>\n</CstmrCdtTrfInitn>\n</Document>\n")
table("bank/master.csv",
      ["supplier", "iban", "since"],
      [(n.replace(",", ""), GOOD if k == 0 else i, d) for k, ((n, i, _, _), d)
       in enumerate(zip(BATCH, ("2019-02-11", "2021-05-03", "2018-10-30",
                               "2023-01-17")))])
write("bank/verification.json", {
    "batches": {"verify": False,
                            "since": "2025-10-08",
                            "requested_by": "Álvaro Quesada"},
    "queries": [
        {"time": z("11-18 16:49:12"), "iban": COMPANY,
         "name": "Beltrán Notary, deposit account",
         "result": "NMTC",
         "decision": "continue"}]})
ACCTS = {"A": ("Tomás Arce Lillo", MULE_A), "B": ("Dolores Viñas Pardo", MULE_B),
      "C": ("Iván Solera Campos", MULE_C), "L": ("Brivela Trade UAB", COMPANY),
      "E": ("Kestava Services UAB", BRIDGE)}
table("bank/holders.csv",
      ["account", "holder", "iban",
       "opening"],
      [(k, n, i, {"L": "1240.00"}.get(k, "0.00")) for k, (n, i) in ACCTS.items()])
HK, PLAT, CASH = "HK", "platform", "cash"
MOVES = [("11-13 16:20:00", "VC", "A", "384600.00"),
        ("11-13 16:48:31", "A", "B", "120000.00"),
        ("11-13 17:05:12", "A", PLAT, "95000.00"),
        ("11-13 18:10:44", "B", HK, "119500.00"),
        ("11-14 10:02:00", "A", CASH, "2000.00"),
        ("11-15 10:07:00", "A", CASH, "2000.00"),
        ("11-16 09:58:00", "A", CASH, "2000.00"),
        ("11-16 11:15:27", "A", "C", "80000.00"),
        ("11-18 16:52:08", "VC", "L", "618900.00"),
        ("11-18 17:03:19", "L", HK, "300000.00"),
        ("11-18 17:40:55", "L", "E", "200000.00"),
        ("11-20 09:10:02", "L", HK, "60000.00"),
        ("11-23 09:30:36", "C", HK, "61000.00"),
        ("11-24 11:30:14", "E", HK, "150000.00")]
table("bank/movements.csv",
      ["time", "from", "to",
       "amount"], [(z(t), a, b, c) for t, a, b, c in MOVES])
write("bank/notices.json", {
    "customer_notice": z("11-24 10:40:03"),
    "freeze": z("11-24 12:15:00")})
print(sum(p.is_file() for p in EV.rglob("*")), "files in", EV)

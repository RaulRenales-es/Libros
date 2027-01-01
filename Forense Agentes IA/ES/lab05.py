# Texto oculto en los correos
import email, re
from email import policy
from html.parser import HTMLParser
from comun import BASE

OCULTA = re.compile(r"font-size:\s*0|display:\s*none"
    r"|visibility:\s*hidden|opacity:\s*0|color:\s*#fff",
    re.I)
SIN_CIERRE = {"br", "img", "hr", "meta", "link", "input"}

class Lector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pila, self.ve, self.no = [], [], []
    def handle_starttag(self, tag, attrs):
        if tag not in SIN_CIERRE:
            estilo = dict(attrs).get("style") or ""
            self.pila.append(bool(OCULTA.search(estilo)))
    def handle_endtag(self, tag):
        if self.pila and tag not in SIN_CIERRE:
            self.pila.pop()
    def handle_data(self, d):
        if d.strip():
            (self.no if any(self.pila)
             else self.ve).append(d.strip())

for p in sorted((BASE / "mail").glob("*.eml")):
    m = email.message_from_bytes(p.read_bytes(),
                                 policy=policy.default)
    r = Lector()
    r.feed(m.get_body(("html",)).get_content())
    print(p.name, "|", m["From"])
    print("   VISIBLE:", " ".join(r.ve))
    print("  ", "OCULTO:", " ".join(r.no) or "-")

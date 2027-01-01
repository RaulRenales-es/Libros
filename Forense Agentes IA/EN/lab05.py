# Hidden text in the emails
import email, re
from email import policy
from html.parser import HTMLParser
from common import BASE

HIDDEN_CSS = re.compile(r"font-size:\s*0|display:\s*none"
    r"|visibility:\s*hidden|opacity:\s*0|color:\s*#fff",
    re.I)
VOID = {"br", "img", "hr", "meta", "link", "input"}

class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.ve, self.no = [], [], []
    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            style = dict(attrs).get("style") or ""
            self.stack.append(bool(HIDDEN_CSS.search(style)))
    def handle_endtag(self, tag):
        if self.stack and tag not in VOID:
            self.stack.pop()
    def handle_data(self, d):
        if d.strip():
            (self.no if any(self.stack)
             else self.ve).append(d.strip())

for p in sorted((BASE / "mail").glob("*.eml")):
    m = email.message_from_bytes(p.read_bytes(),
                                 policy=policy.default)
    r = Reader()
    r.feed(m.get_body(("html",)).get_content())
    print(p.name, "|", m["From"])
    print("   VISIBLE:", " ".join(r.ve))
    print("  ", "HIDDEN:", " ".join(r.no) or "-")

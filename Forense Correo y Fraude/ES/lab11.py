import base64
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit
from comun import *


class Enlaces(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sale, self.abierto = [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a":
            self.abierto = a.get("href")
        elif tag == "img":
            self.sale.append(("img", a.get("src"), a.get("width")))

    def handle_data(self, t):
        if self.abierto:
            self.sale.append(("a", self.abierto, t))
            self.abierto = None


for nombre, m in correos():
    h = m.get_body(("html",))
    if h is None:
        continue
    e = Enlaces()
    e.feed(h.get_content())
    for tag, url, t in e.sale:
        if tag == "img":
            print(nombre, "imagen de", t, "px:", url)
            continue
        print(nombre, "se lee: ", t)
        print("    ", "va a:   ", urlsplit(url).hostname)
        for k, (v,) in parse_qs(urlsplit(url).query).items():
            if k == "c":
                v = base64.urlsafe_b64decode(v + "=" * (-len(v) % 4)).decode()
            print("    ", k, "=", v)
    for n in lee_csv("navegacion.csv"):
        if urlsplit(n["url"]).hostname == urlsplit(e.sale[0][1]).hostname:
            print("visitado:", hora(n["hora"]),
                  n["equipo"])

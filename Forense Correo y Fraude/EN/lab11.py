import base64
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit
from common import *


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out, self.open_href = [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a":
            self.open_href = a.get("href")
        elif tag == "img":
            self.out.append(("img", a.get("src"), a.get("width")))

    def handle_data(self, t):
        if self.open_href:
            self.out.append(("a", self.open_href, t))
            self.open_href = None


for name, m in mails():
    h = m.get_body(("html",))
    if h is None:
        continue
    e = Links()
    e.feed(h.get_content())
    for tag, url, t in e.out:
        if tag == "img":
            print(name, "image of", t, "px:", url)
            continue
        print(name, "it reads:", t)
        print("    ", "goes to: ", urlsplit(url).hostname)
        for k, (v,) in parse_qs(urlsplit(url).query).items():
            if k == "c":
                v = base64.urlsafe_b64decode(v + "=" * (-len(v) % 4)).decode()
            print("    ", k, "=", v)
    for n in read_csv("browsing.csv"):
        if urlsplit(n["url"]).hostname == urlsplit(e.out[0][1]).hostname:
            print("visited:", stamp(n["time"]),
                  n["computer"])

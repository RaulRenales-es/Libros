from common import *


def text(b):
    return [x.decode() for x in re.findall(rb"\((.*?)\) Tj", b)]


for name, m in mails():
    for a in m.iter_attachments():
        b = a.get_content()
        cuts = [x.end() for x in re.finditer(rb"%%EOF\n?", b)]
        print(name, a.get_filename(), len(b), "bytes ·",
              "revisions:", len(cuts))
        start = 0
        for i, end in enumerate(cuts, 1):
            piece = b[start:end]
            prog = re.search(rb"/Producer \((.*?)\)", piece)
            f = re.search(rb"/(CreationDate|ModDate) \((.*?)\)", piece)
            print(f"   {i}.", prog[1].decode(), "·", f[1].decode(),
                  f[2].decode())
            print("     ", [x for x in text(piece) if "IBAN" in x][0])
            start = end
orig, alt = (next(m.iter_attachments()).get_content()
             for n, m in mails() if n in ("m02", "m04"))
print("the original is whole inside the altered one:",
      alt.startswith(orig))

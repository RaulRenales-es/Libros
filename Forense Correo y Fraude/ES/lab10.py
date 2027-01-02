from comun import *


def texto(b):
    return [x.decode() for x in re.findall(rb"\((.*?)\) Tj", b)]


for nombre, m in correos():
    for a in m.iter_attachments():
        b = a.get_content()
        cortes = [x.end() for x in re.finditer(rb"%%EOF\n?", b)]
        print(nombre, a.get_filename(), len(b), "bytes ·",
              "revisiones:", len(cortes))
        ini = 0
        for i, fin in enumerate(cortes, 1):
            trozo = b[ini:fin]
            prog = re.search(rb"/Producer \((.*?)\)", trozo)
            f = re.search(rb"/(CreationDate|ModDate) \((.*?)\)", trozo)
            print(f"   {i}.", prog[1].decode(), "·", f[1].decode(),
                  f[2].decode())
            print("     ", [x for x in texto(trozo) if "IBAN" in x][0])
            ini = fin
orig, alt = (next(m.iter_attachments()).get_content()
             for n, m in correos() if n in ("m02", "m04"))
print("el original está entero dentro del alterado:",
      alt.startswith(orig))

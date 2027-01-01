import struct
from comun import *

for f in sorted((EV / "ofertas").glob("*.png")):
    b, i, tipos = f.read_bytes(), 8, []
    while i < len(b):
        n, tipo = struct.unpack_from(">I4s", b, i)
        tipos.append(tipo.decode())
        if tipo == b"caBX":
            d = b[i + 8:i + 8 + n]
            print(f.name, "lleva datos C2PA:",
                  n, "bytes", b"c2pa" in d)
        i += n + 12
    print(f.name, tipos)

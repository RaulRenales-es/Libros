import struct
from common import *

for f in sorted((EV / "bids").glob("*.png")):
    b, i, kinds = f.read_bytes(), 8, []
    while i < len(b):
        n, kind = struct.unpack_from(">I4s", b, i)
        kinds.append(kind.decode())
        if kind == b"caBX":
            d = b[i + 8:i + 8 + n]
            print(f.name, "carries C2PA data:",
                  n, "bytes", b"c2pa" in d)
        i += n + 12
    print(f.name, kinds)

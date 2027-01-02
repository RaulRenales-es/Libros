import base64
from datetime import timedelta
from comun import *

INI = datetime(1601, 1, 1, tzinfo=UTC)


def hilo(t):
    # Thread-Index: hora de creación, GUID y una marca por respuesta
    b = base64.b64decode(t)
    base = int.from_bytes(b[1:6], "big") << 24
    fechas = [base]
    for i in range(22, len(b), 5):
        n = int.from_bytes(b[i:i + 4], "big")
        desp = 23 if n >> 31 else 18
        fechas.append(base + ((n & 2**31 - 1) << desp))
    return b[6:22].hex()[:8], [INI + timedelta(microseconds=f // 10)
                               for f in fechas]


for nombre, m in correos():
    fecha = m["Date"].datetime
    print(nombre, hora(fecha), "huso", fecha.strftime("%z"),
          "entrega",
          f"{(entrada(m)[2] - fecha).total_seconds():+.0f} s")
    if m["In-Reply-To"]:
        print("   ", "responde a", m["In-Reply-To"])
    if m["Thread-Index"]:
        g, f = hilo(m["Thread-Index"])
        print("   ", "hilo", g, "·",
              " → ".join(hora(x) for x in f))

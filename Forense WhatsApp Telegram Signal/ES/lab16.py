import struct
from comun import *

d = (EV / "ivan" / "captura.png").read_bytes()
p = 8
while p < len(d):
    n, tipo = struct.unpack(">I4s", d[p:p + 8])
    c = d[p + 8:p + 8 + n]
    if tipo == b"IHDR":
        print("IHDR", *struct.unpack(">II", c[:8]))
    elif tipo == b"tEXt":
        print("tEXt", c.replace(b"\0", b" = ").decode("latin-1"))
    elif tipo == b"tIME":
        print("tIME", "{}-{:02}-{:02} {:02}:{:02}:{:02} UTC".format(
            *struct.unpack(">HBBBBB", c)))
    p += 12 + n
v = lee_json("ivan", "captura_transcrita.json")
print("Hora de la barra del teléfono:",
      v["barra_hora"])
for b in v["burbujas"]:
    dudas = []
    if b["hora"] > v["barra_hora"]:
        dudas.append("posterior a la barra")
    if b["lado"] == "izquierda" and b["tics"]:
        dudas.append("recibido y con tics")
    print(" ", b["hora"], b["lado"], b["texto"][:30], "<-" if dudas
          else "", "; ".join(dudas))

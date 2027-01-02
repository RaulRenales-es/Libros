from comun import *
from firma import comprueba


def mira(texto, b):
    d, cuerpo, vale = next(x for x in comprueba(b)
                           if x[0] == "orbaneja.example")
    print(f"{texto:<34}", "cuerpo", cuerpo, "·",
          "firma", vale)


b = crudo("m05")
mira("tal como llegó", b)
corte = b.rindex(b"--\r\n")
print("  añadido por la lista:",
      b[corte:].decode().split("\r\n")[1])
b = b[:corte]
mira("sin el pie de la lista", b)
b = b.replace(b"Subject: [Asofundi] ", b"Subject: ")
mira("y con el asunto original", b)

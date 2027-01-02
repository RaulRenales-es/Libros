from comun import *

tope = sql(IVAN, "SELECT Z_MAX FROM Z_PRIMARYKEY "
           "WHERE Z_NAME='WAMessage'")[0][0]
filas = sql(IVAN, """SELECT Z_PK, ZSORT, ZMESSAGEDATE, ZISFROMME,
        ZSTANZAID, ZTEXT FROM ZWAMESSAGE WHERE ZCHATSESSION = 1
        ORDER BY ZMESSAGEDATE""")
print("Contador de la tabla:", tope)
previo = 0
for pk, orden, f, yo, clave, txt in filas:
    dudas = []
    if pk > tope:
        dudas.append("supera el contador")
    if pk < previo:
        dudas.append("la anterior va después")
    if sum(x[1] == orden for x in filas) > 1:
        dudas.append("orden repetido")
    if f == int(f):
        dudas.append("segundos exactos")
    if not yo and origen(clave) == "iOS":
        dudas.append("cliente iOS")
    previo = pk
    print(pk, int(orden), hora(apple(f)), origen(clave),
          (txt or "[audio]")[:24])
    if dudas:
        print("    <-", "; ".join(dudas))

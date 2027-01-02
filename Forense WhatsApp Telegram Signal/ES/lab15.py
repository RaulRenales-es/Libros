import re
from comun import *

t = (EV / "ivan" / "chat_exportado.txt"
     ).read_text("utf-8")
LINEA = re.compile(r"\u200e?\[(.+?), (.+?)\] (.+?): (.*)")
txt = []
for l in t.splitlines():
    dia, h, quien, cuerpo = LINEA.match(l).groups()
    d = datetime.strptime(dia + h, "%d/%m/%y%H:%M:%S")
    txt.append((d.replace(tzinfo=LOCAL).astimezone(UTC), cuerpo))


def compara(nombre, filas):
    print(nombre)
    base = {d.replace(microsecond=0): x for d, x in filas}
    for d, cuerpo in txt:
        if d not in base:
            print("   +", hora(d), cuerpo)
        elif base[d] and base[d] != cuerpo:
            print("   ≠", hora(d), "no coincide")
            print("    ", "exportado:", cuerpo)
            print("    ", "en la base:", base[d])


compara("Exportación frente a la copia de Iván",
        [(apple(d), x) for d, x in sql(
            IVAN, "SELECT ZMESSAGEDATE, ZTEXT FROM ZWAMESSAGE")])
compara("Exportación frente al teléfono de Nuria",
        [(ms(d), x) for d, x in sql_wal(
            NURIA, "SELECT timestamp, text_data FROM message")])

import struct
from comun import *

bd = bytearray(NURIA.read_bytes())
wal = NURIA.with_name("msgstore.db-wal").read_bytes()
tam, sal1 = struct.unpack(">I", wal[8:12])[0], wal[16:24]
# Modo de diario clásico: así la copia se abre sin su -wal
bd[18:20] = b"\x01\x01"
antes, k = {}, 0
with tempfile.TemporaryDirectory() as tmp:
    for p in range(32, len(wal), 24 + tam):
        pag, fin = struct.unpack(">II", wal[p:p + 8])
        if wal[p + 8:p + 16] != sal1:
            break
        datos = bytearray(wal[p + 24:p + 24 + tam])
        if pag == 1:
            datos[18:20] = b"\x01\x01"
        ini = (pag - 1) * tam
        bd[ini:ini + tam] = datos
        if not fin:
            continue
        # fin > 0: aquí termina una transacción
        k += 1
        f = Path(tmp) / f"{k}.db"
        f.write_bytes(bd)
        filas = {i: (t, x) for i, t, x in sql(
            f, "SELECT _id, message_type, text_data FROM message "
            "WHERE _id > 5111")}
        for i, v in filas.items():
            if antes.get(i) != v:
                print("Cambio", k, "|", i,
                      "tipo", v[0], v[1])
        antes = filas
for x in (EV / "elsa" / "grupo_exportado.txt"
          ).read_text("utf-8").splitlines()[-2:]:
    print("Elsa:", x)

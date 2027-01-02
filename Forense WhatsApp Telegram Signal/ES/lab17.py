import base64, hashlib, struct
from comun import *

f = (EV / "ivan" / "nota_de_voz.opus").read_bytes()
p = paginas = gran = 0
while p < len(f):
    assert f[p:p + 4] == b"OggS"
    gran, n = struct.unpack("<q", f[p + 6:p + 14])[0], f[p + 26]
    cuerpo = p + 27 + n
    largo = sum(f[p + 27:cuerpo])
    if f[cuerpo:cuerpo + 8] == b"OpusTags":
        m = struct.unpack("<I", f[cuerpo + 8:cuerpo + 12])[0]
        print("Codificador declarado:",
              f[cuerpo + 12:cuerpo + 12 + m].decode())
    p, paginas = cuerpo + largo, paginas + 1
# Opus cuenta siempre a 48.000 muestras por segundo
print(paginas, "páginas,", gran / 48000, "s,", len(f),
      "bytes")
h = base64.b64encode(hashlib.sha256(f).digest()).decode()
print("SHA-256:", h)
i, clave, n, hc = sql(
    Path("copia_descifrada.db"), """
    SELECT m._id, m.key_id, m.timestamp, a.file_hash FROM message m
    JOIN message_media a ON a.message_row_id = m._id""")[0]
print("Mismo hash en la copia de Nuria:", h == hc, "|", i, hora(ms(n)))
otro = sql(IVAN, f"SELECT Z_PK, ZISFROMME FROM ZWAMESSAGE "
           f"WHERE ZSTANZAID = '{clave}'")[0]
print("Mismo identificador en la copia de Iván:", otro[0],
      "recibido" if not otro[1] else "")

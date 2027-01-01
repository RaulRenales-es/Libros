import hashlib
from comun import *

m = Memoria()
p = next(x for x in m.procesos() if x["pid"] == 2216)
z = next(z for z in m.zonas(p) if z["tipo"] == 0 and z["prot"] == 7)
d = bytearray(m.lee(z["ini"], z["fin"] - z["ini"], p["dtb"]))
pe = struct.unpack_from("<I", d, 0x3C)[0]
print("firmas:", bytes(d[:2]), bytes(d[pe:pe + 4]))
print("máquina:", hex(struct.unpack_from("<H", d, pe + 4)[0]),
      "| sección:", bytes(d[0x188:0x18D]))
sha = lambda b: hashlib.sha256(b).hexdigest()[:16]
print("tal como está: ", sha(d))
d[:2], d[pe:pe + 4] = b"MZ", b"PE\0\0"
print("reconstruida:  ", sha(d))
i = d.find(b"CFG4")
n, clave = struct.unpack_from("<HB", d, i + 4)
print("configuración en", hex(z["ini"] + i), n, "bytes",
      "clave", hex(clave))
cfg = json.loads(bytes(b ^ clave for b in d[i + 7:i + 7 + n]))
for k, v in cfg.items():
    print(f"  {k}: {v}")
q4 = next(x for x in m.procesos() if x["pid"] == 4012)
otra = m.lee(0x3B0000000, PAG, q4["dtb"])
print("misma página de código en 4012:",
      otra == d[PAG:2 * PAG])

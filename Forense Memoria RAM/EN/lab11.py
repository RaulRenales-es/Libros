import hashlib
from common import *

m = Memory()
p = next(x for x in m.processes() if x["pid"] == 2216)
z = next(z for z in m.regions(p) if z["kind"] == 0 and z["prot"] == 7)
d = bytearray(m.read(z["start"], z["end"] - z["start"], p["dtb"]))
pe = struct.unpack_from("<I", d, 0x3C)[0]
print("signatures:", bytes(d[:2]), bytes(d[pe:pe + 4]))
print("machine:", hex(struct.unpack_from("<H", d, pe + 4)[0]),
      "| section:", bytes(d[0x188:0x18D]))
sha = lambda b: hashlib.sha256(b).hexdigest()[:16]
print("as found:      ", sha(d))
d[:2], d[pe:pe + 4] = b"MZ", b"PE\0\0"
print("reconstructed: ", sha(d))
i = d.find(b"CFG4")
n, key = struct.unpack_from("<HB", d, i + 4)
print("configuration at", hex(z["start"] + i), n, "bytes",
      "key", hex(key))
cfg = json.loads(bytes(b ^ key for b in d[i + 7:i + 7 + n]))
for k, v in cfg.items():
    print(f"  {k}: {v}")
q4 = next(x for x in m.processes() if x["pid"] == 4012)
other = m.read(0x3B0000000, PAG, q4["dtb"])
print("same code page in 4012:",
      other == d[PAG:2 * PAG])

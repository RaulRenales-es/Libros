# Reads the Salitre case memory image. Standard library only.
import json, struct
from datetime import datetime, timedelta, timezone
from pathlib import Path

EV = Path("evidence")
PAG = 4096
NX, D, W, P = 1 << 63, 1 << 6, 1 << 1, 1


def to_utc(ft):
    # FILETIME: 100 ns intervals since 1 January 1601 (UTC)
    if not ft:
        return None
    return datetime(1601, 1, 1, tzinfo=timezone.utc) + timedelta(
        microseconds=ft // 10)


def hms(ft):
    return to_utc(ft).strftime("%H:%M:%S") if ft else "-"


class Memory:
    def __init__(self):
        self.raw = (EV / "memory.raw").read_bytes()
        self.pf = (EV / "pagefile.bin").read_bytes()
        i = self.raw.find(b"NUCLEO64")
        fields = struct.unpack_from("<8Q", self.raw, i + 8)
        (self.dtb, self.plist, self.drivers, self.callbacks,
         self.pids, self.boot, self.base, _) = fields

    def pte(self, va, dtb=None):
        # Walks the four levels and returns (entry, physical address)
        table = dtb or self.dtb
        for level in (39, 30, 21, 12):
            pos = (table & 0xFFFFFFFFFF000) + ((va >> level) & 511) * 8
            e = struct.unpack_from("<Q", self.raw, pos)[0]
            if not e & P:
                return e, None
            if level == 21 and e & 0x80:
                return e, (e & 0xFFFFFFFE00000) + (va & 0x1FFFFF)
            table = e
        return e, (e & 0xFFFFFFFFFF000) + (va & 0xFFF)

    def read(self, va, n, dtb=None):
        out = b""
        while n:
            k = min(n, PAG - va % PAG)
            e, fis = self.pte(va, dtb)
            if fis is not None:
                out += self.raw[fis:fis + k]
            elif e & 0x800:    # in the pagefile
                pos = (e >> 12) * PAG + va % PAG
                out += self.pf[pos:pos + k]
            else:
                out += bytes(k)
            va, n = va + k, n - k
        return out

    def q(self, va, n=1, dtb=None):
        v = struct.unpack(f"<{n}Q", self.read(va, 8 * n, dtb))
        return v[0] if n == 1 else v

    def text(self, va, dtb=None):
        n = struct.unpack("<I", self.read(va, 4, dtb))[0]
        b = self.read(va + 4, min(n, 2000), dtb)
        return b.decode("utf-16-le", "replace")

    def process(self, va):
        if self.read(va - 16, 4) != b"Proc":
            return None
        k = ("dtb pid ppid create end nxt prv vad peb").split()
        p = dict(zip(k, self.q(va, 9)), va=va)
        p["name"] = self.read(va + 72, 16).split(b"\0")[0].decode()
        return p

    def sweep(self, tag):
        # Sweeps physical memory: 16-byte header aligned to 16
        i = self.raw.find(tag)
        while i >= 0:
            if i % 16 == 0 and self.raw[i + 4:i + 8] == b"POOL":
                yield self.base + i + 16
            i = self.raw.find(tag, i + 4)

    def processes(self):
        v = [self.process(x) for x in self.sweep(b"Proc")]
        return sorted(v, key=lambda p: p["create"])

    def regions(self, p):
        # Descriptor tree: ranges reserved by the process
        def visit(va):
            if va:
                start, end, left, right, prot, kind, fref = self.q(va, 7)
                yield from visit(left)
                yield dict(start=start, end=end, prot=prot,
                           kind=kind, fref=fref)
                yield from visit(right)
        return list(visit(p["vad"]))

    def file_obj(self, va):
        # (name, delete pending)
        if not va:
            return "", False
        return self.text(va + 8), bool(self.q(va))

    def modules(self, p):
        # List the process itself keeps in user space
        va, out = self.q(p["peb"] + 16, 1, p["dtb"]), []
        while va:
            nxt, base, size, name = self.q(va, 4, p["dtb"])
            out.append((base, size, self.text(name, p["dtb"])))
            va = nxt
        return out

    def cmdline(self, p):
        return self.text(self.q(p["peb"] + 8, 1, p["dtb"]), p["dtb"])

    def threads(self):
        for va in self.sweep(b"Thrd"):
            k = "tid owner begin create end".split()
            yield dict(zip(k, self.q(va, 5)))

    def connections(self):
        for va in self.sweep(b"TcpE"):
            d, lp, rp, create, end = self.q(va, 5)
            ip = lambda b: ".".join(map(str, b))
            b = self.read(va + 40, 8)
            yield dict(owner=d, local=f"{ip(b[:4])}:{lp}",
                       remoto=f"{ip(b[4:])}:{rp}", create=create, end=end)

    def all_drivers(self, hidden=False):
        v, out = self.drivers, []
        if hidden:
            vas = list(self.sweep(b"Driv"))
        else:
            vas, a = [], self.q(v)
            while a != v:
                vas.append(a)
                a = self.q(a)
        for a in vas:
            _, _, base, size, name = self.q(a, 5)
            out.append((base, size, self.text(name), a))
        return out


PROT = {1: "R--", 3: "RW-", 5: "R-X", 7: "RWX"}


def perms(e):
    return "R" + ("W" if e & W else "-") + ("-" if e & NX else "X")


def capture():
    f = EV / "capture.json"
    return json.loads(f.read_text("utf-8"))

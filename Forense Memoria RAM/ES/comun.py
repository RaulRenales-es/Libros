# Lectura de la memoria del caso Salitre. Solo biblioteca estándar.
import json, struct
from datetime import datetime, timedelta, timezone
from pathlib import Path

EV = Path("evidencia")
PAG = 4096
NX, D, W, P = 1 << 63, 1 << 6, 1 << 1, 1


def hora(ft):
    # FILETIME: intervalos de 100 ns desde el 1 de enero de 1601 (UTC)
    if not ft:
        return None
    return datetime(1601, 1, 1, tzinfo=timezone.utc) + timedelta(
        microseconds=ft // 10)


def hms(ft):
    return hora(ft).strftime("%H:%M:%S") if ft else "-"


class Memoria:
    def __init__(self):
        self.raw = (EV / "memoria.raw").read_bytes()
        self.pf = (EV / "pagefile.bin").read_bytes()
        i = self.raw.find(b"NUCLEO64")
        campos = struct.unpack_from("<8Q", self.raw, i + 8)
        (self.dtb, self.lista, self.drivers, self.avisos,
         self.pids, self.arranque, self.base, _) = campos

    def pte(self, va, dtb=None):
        # Recorre los cuatro niveles: (entrada, dirección física)
        tabla = dtb or self.dtb
        for nivel in (39, 30, 21, 12):
            pos = (tabla & 0xFFFFFFFFFF000) + ((va >> nivel) & 511) * 8
            e = struct.unpack_from("<Q", self.raw, pos)[0]
            if not e & P:
                return e, None
            if nivel == 21 and e & 0x80:
                return e, (e & 0xFFFFFFFE00000) + (va & 0x1FFFFF)
            tabla = e
        return e, (e & 0xFFFFFFFFFF000) + (va & 0xFFF)

    def lee(self, va, n, dtb=None):
        sal = b""
        while n:
            k = min(n, PAG - va % PAG)
            e, fis = self.pte(va, dtb)
            if fis is not None:
                sal += self.raw[fis:fis + k]
            elif e & 0x800:    # en el archivo de paginación
                pos = (e >> 12) * PAG + va % PAG
                sal += self.pf[pos:pos + k]
            else:
                sal += bytes(k)
            va, n = va + k, n - k
        return sal

    def q(self, va, n=1, dtb=None):
        v = struct.unpack(f"<{n}Q", self.lee(va, 8 * n, dtb))
        return v[0] if n == 1 else v

    def texto(self, va, dtb=None):
        n = struct.unpack("<I", self.lee(va, 4, dtb))[0]
        b = self.lee(va + 4, min(n, 2000), dtb)
        return b.decode("utf-16-le", "replace")

    def proceso(self, va):
        if self.lee(va - 16, 4) != b"Proc":
            return None
        k = ("dtb pid ppid crea fin sig ant vad peb").split()
        p = dict(zip(k, self.q(va, 9)), va=va)
        p["nombre"] = self.lee(va + 72, 16).split(b"\0")[0].decode()
        return p

    def busca(self, tag):
        # Recorre la memoria física: cabecera de 16 bytes alineada a 16
        i = self.raw.find(tag)
        while i >= 0:
            if i % 16 == 0 and self.raw[i + 4:i + 8] == b"POOL":
                yield self.base + i + 16
            i = self.raw.find(tag, i + 4)

    def procesos(self):
        v = [self.proceso(x) for x in self.busca(b"Proc")]
        return sorted(v, key=lambda p: p["crea"])

    def zonas(self, p):
        # Árbol de descriptores: rangos reservados por el proceso
        def baja(va):
            if va:
                ini, fin, izq, der, prot, tipo, fich = self.q(va, 7)
                yield from baja(izq)
                yield dict(ini=ini, fin=fin, prot=prot,
                           tipo=tipo, fich=fich)
                yield from baja(der)
        return list(baja(p["vad"]))

    def fichero(self, va):
        # (nombre, pendiente de borrado)
        if not va:
            return "", False
        return self.texto(va + 8), bool(self.q(va))

    def modulos(self, p):
        # Lista que el propio proceso mantiene en su espacio de usuario
        va, sal = self.q(p["peb"] + 16, 1, p["dtb"]), []
        while va:
            sig, base, tam, nom = self.q(va, 4, p["dtb"])
            sal.append((base, tam, self.texto(nom, p["dtb"])))
            va = sig
        return sal

    def orden(self, p):
        return self.texto(self.q(p["peb"] + 8, 1, p["dtb"]), p["dtb"])

    def hilos(self):
        for va in self.busca(b"Thrd"):
            k = "tid prop inicio crea fin".split()
            yield dict(zip(k, self.q(va, 5)))

    def conexiones(self):
        for va in self.busca(b"TcpE"):
            d, lp, rp, crea, fin = self.q(va, 5)
            ip = lambda b: ".".join(map(str, b))
            b = self.lee(va + 40, 8)
            yield dict(prop=d, local=f"{ip(b[:4])}:{lp}",
                       remoto=f"{ip(b[4:])}:{rp}", crea=crea, fin=fin)

    def controladores(self, oculto=False):
        v, sal = self.drivers, []
        if oculto:
            vas = list(self.busca(b"Driv"))
        else:
            vas, a = [], self.q(v)
            while a != v:
                vas.append(a)
                a = self.q(a)
        for a in vas:
            _, _, base, tam, nom = self.q(a, 5)
            sal.append((base, tam, self.texto(nom), a))
        return sal


PROT = {1: "R--", 3: "RW-", 5: "R-X", 7: "RWX"}


def permisos(e):
    return "R" + ("W" if e & W else "-") + ("-" if e & NX else "X")


def captura():
    f = EV / "captura.json"
    return json.loads(f.read_text("utf-8"))

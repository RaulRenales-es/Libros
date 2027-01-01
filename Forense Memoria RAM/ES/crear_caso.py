# Genera el expediente Salitre. AVISO: este archivo contiene la solución.
# Todo es inofensivo: no hay código malicioso, solo datos con su forma.
import base64, json, random, struct
from datetime import datetime, timezone
from comun import EV, PAG, NX, D, W, P

MARCOS = 8192                                 # 32 MiB de memoria física
BASE = 0xFFFF800000000000     # memoria física vista por el núcleo
R = random.Random(20261203)
ram = bytearray(MARCOS * PAG)
paginado = bytearray()
libres = [m for m in range(16, MARCOS) if not 0xA0 <= m < 0x100]
R.shuffle(libres)
disco = {}


def ft(h, seg_extra=0):
    hh, mm, ss = map(int, h.split(":"))
    t = datetime(2026, 12, 3, hh, mm, ss, tzinfo=timezone.utc)
    return int((t.timestamp() + 11644473600 + seg_extra) * 10**7)


def marco(rango=None):
    if rango:
        m = next(x for x in libres if rango[0] <= x < rango[1])
        libres.remove(m)
        return m
    return libres.pop()


def seguidos(n):
    m = next(x for x in sorted(libres) if x > 2000
             and all(x + i in libres for i in range(n)))
    for i in range(n):
        libres.remove(m + i)
    return m


def pon(fis, datos):
    ram[fis:fis + len(datos)] = datos


def q(fis, *v):
    pon(fis, struct.pack(f"<{len(v)}Q", *v))


# --- objetos del núcleo: etiqueta, POOL y tamaño ---
bolsa = {}


def objeto(tag, tam, rango=None):
    tam = (tam + 31) & ~15
    clave = rango or "gen"
    m, pos = bolsa.get(clave, (None, PAG))
    if pos + tam > PAG:
        m, pos = marco(rango), 0
    bolsa[clave] = (m, pos + tam + 16 * R.randrange(1, 9))
    fis = m * PAG + pos
    pon(fis, tag + b"POOL" + struct.pack("<Q", tam))
    return fis + 16


def cadena(s):
    b = s.encode("utf-16-le")
    return struct.pack("<I", len(b)) + b


def texto(s, tag=b"Strn"):
    f = objeto(tag, len(cadena(s)))
    pon(f, cadena(s))
    return BASE + f


def fichero(nombre, borrado=0):
    f = objeto(b"File", 8 + len(cadena(nombre)))
    q(f, borrado)
    pon(f + 8, cadena(nombre))
    return BASE + f


# --- tablas de páginas x86-64 de cuatro niveles ---
def nueva_tabla():
    return marco() * PAG


nucleo = nueva_tabla()
pdpt, pd = nueva_tabla(), nueva_tabla()
q(nucleo + 256 * 8, pdpt | P | W)
q(pdpt, pd | P | W)
for i in range(16):                           # páginas grandes de 2 MiB
    q(pd + i * 8, NX | i << 21 | 0x80 | D | W | P)


def mapea(dtb, va, entrada):
    t = dtb
    for nivel in (39, 30, 21):
        pos = t + ((va >> nivel) & 511) * 8
        e = struct.unpack_from("<Q", ram, pos)[0]
        if not e:
            e = nueva_tabla() | 7
            q(pos, e)
        t = e & 0xFFFFFFFFFF000
    q(t + ((va >> 12) & 511) * 8, entrada)


def ejecutable(nombre, semilla, paginas=3, mensajes=()):
    # Forma de un PE: cabecera, código pseudoaleatorio y datos
    r = random.Random(semilla)
    c = bytearray(PAG)
    c[0:2] = b"MZ"
    c[0x3C] = 0x80
    c[0x80:0x86] = b"PE\0\0\x64\x86"
    struct.pack_into("<HI", c, 0x86, 2, 1764720000 + semilla)
    c[0x188:0x190], c[0x1B0:0x1B8] = b".text\0\0\0", b".data\0\0\0"
    cod = bytearray(r.randbytes(PAG * (paginas - 2)))
    for k in range(0, len(cod), 0x200):       # inicio típico de función
        cod[k:k + 8] = bytes.fromhex("4883ec2848895c24")
    dat = bytearray(PAG)
    dat[:] = b"\0".join(m.encode() for m in mensajes).ljust(PAG, b"\0")
    return bytes(c + cod + dat)


class Proceso:
    def __init__(s, pid, ppid, nombre, crea, fin=0, rango=None):
        s.pid, s.fis = pid, objeto(b"Proc", 96, rango)
        s.va, s.nombre = BASE + s.fis, nombre
        s.dtb = nueva_tabla()
        q(s.dtb + 256 * 8, pdpt | P | W)
        q(s.fis, s.dtb, pid, ppid, crea, fin)
        pon(s.fis + 72, nombre.encode()[:15].ljust(16, b"\0"))
        s.zonas, s.mods, s.monton = [], [], 0x20000000000 + pid * 0x100000
        s.cursor = s.monton

    def zona(s, va, datos, prot, tipo=0, fich=0, real=None, marcos=None,
             fuera=()):
        n = (len(datos) + PAG - 1) // PAG
        usados = []
        for i in range(n):
            pr, trozo = real or prot, datos[i * PAG:(i + 1) * PAG]
            bits = P | 4 | (W if pr & 2 else 0) | (0 if pr & 4 else NX)
            if i in fuera:
                e = len(paginado) // PAG << 12 | 0x800
                mapea(s.dtb, va + i * PAG, e)
                paginado.extend(trozo.ljust(PAG, b"\0"))
                continue
            m = marcos[i] if marcos else marco()
            pon(m * PAG, trozo)
            bits |= D if pr & 2 else 0
            mapea(s.dtb, va + i * PAG, m << 12 | bits)
            usados.append(m)
        s.zonas.append((va, va + n * PAG, prot, tipo, fich))
        return usados

    def escribe(s, datos):
        # Reserva en el montón del usuario y devuelve la dirección
        va, s.cursor = s.cursor, s.cursor + ((len(datos) + 15) & ~15)
        s.mem[va - s.monton:va - s.monton + len(datos)] = datos
        return va

    def prepara(s, orden, imagen, mods, extra=()):
        s.mem = bytearray(2 * PAG)
        peb = s.escribe(bytes(24))
        o = s.escribe(cadena(orden))
        ant, primero = None, 0
        for nom, base, tam in mods:
            t = s.escribe(cadena(nom))
            e = s.escribe(struct.pack("<4Q", 0, base, tam, t))
            if ant:
                struct.pack_into("<Q", s.mem, ant - s.monton, e)
            primero, ant = primero or e, e
        struct.pack_into("<3Q", s.mem, 0, imagen, o, primero)
        for x in extra:
            if x[0] is not None:
                s.cursor = s.monton + x[0]
            s.escribe(x[1])
        s.zona(s.monton, bytes(s.mem), 3)
        q(s.fis + 64, peb)

    def cierra(s):
        def arbol(z):
            if not z:
                return 0
            k = len(z) // 2
            f = objeto(b"Vad ", 56)
            a, b, prot, tipo, fich = z[k]
            q(f, a, b, arbol(z[:k]), arbol(z[k + 1:]), prot, tipo, fich)
            return BASE + f
        q(s.fis + 56, arbol(sorted(s.zonas)))

    def hilo(s, tid, inicio, crea, fin=0):
        f = objeto(b"Thrd", 40)
        q(f, tid, s.va, inicio, crea, fin)


# --- módulos: las páginas de imagen se comparten entre procesos ---
S32, PRO = "C:\\Sistema\\", "C:\\Programas\\"
SYS = 0x7FF800000000
IMG = 0x7FF600000000
comunes, ficheros = {}, {}


def modulo(p, ruta, va, semilla, parches=(), paginas=3, borrado=0):
    if ruta not in comunes:
        datos = ejecutable(ruta, semilla, paginas)
        if not borrado:
            disco[ruta.split("\\")[-1]] = datos
        ms = [marco() for _ in range(paginas)]
        comunes[ruta] = datos, ms
        ficheros[ruta] = fichero(ruta, borrado)
    datos, ms = comunes[ruta]
    datos, ms = bytearray(datos), list(ms)
    for pos, b in parches:                    # copia privada al escribir
        datos[pos:pos + len(b)] = b
    for i in {pos // PAG for pos, _ in parches}:
        ms[i] = marco()
    p.zona(va, bytes(datos), 7, 1, ficheros[ruta], real=5, marcos=ms)
    return ruta, va, paginas * PAG


GANCHO = (0x1400, b"\xe9" + struct.pack("<i", 0x10001000 - 0x1405))
CENT = SYS + 0x10000000
CIEGO = (0x1A00, b"\x33\xc0\xc3")             # xor eax,eax; ret

procs = []


def crea(pid, ppid, nombre, h, orden=None, carpeta=S32, fin=0, parches=(),
         cent=False, extra=(), rango=None, zonas=(), hilos=(), ruta=None):
    p = Proceso(pid, ppid, nombre, ft(h), fin, rango)
    procs.append(p)
    if fin:
        q(p.fis, 0)
        p.cierra()
        return p
    img = IMG + pid * 0x100000
    sem = 7 + sum((ruta or nombre).encode())
    propio = modulo(p, ruta or carpeta + nombre, img, sem,
                    borrado=bool(ruta))
    m = [(carpeta + nombre,) + propio[1:],    # lo que el proceso declara
         modulo(p, S32 + "sysapi.dll", SYS, 4, parches)]
    if cent:
        m.append(modulo(p, PRO + "Centinela\\centinela.dll", CENT, 5))
    p.prepara(orden or carpeta + nombre, img, m, extra)
    for z in zonas:
        p.zona(*z[0], **z[1])
    p.hilo(pid + 4, img + 0x1000, ft(h, 0.02))
    for tid, ini, hh in hilos:
        p.hilo(tid, ini, ft(hh))
    p.cierra()
    return p


# --- contenido inyectado: texto inofensivo ---
CFG = json.dumps({"c2": "203.0.113.77:443", "id": "BN-7731",
                  "intervalo": 90, "clave_reg": "GestDocSync",
                  "objetivo": ["*.xlsx", "*.pdf"]}).encode()
iny = bytearray(ejecutable("r4", 99, 4, ["DEMO SALITRE"]))
iny[0:2], iny[0x80:0x84] = bytes(2), bytes(4)  # firmas borradas
pos = 3 * PAG - 60                            # cruza a la cuarta página
bloque = b"CFG4" + struct.pack("<HB", len(CFG), 0x5A)
bloque += bytes(c ^ 0x5A for c in CFG)
iny[pos:pos + len(bloque)] = bloque
INY = 0x1F0000000

ETAPA2 = "# DEMO INOFENSIVA" + "\n"
ETAPA2 += "$o='hxxp://descarga.example/r4'\n"
ETAPA2 += "# reserva RWX en gestdoc.exe y copia r4"
ETAPA1 = "$d='" + base64.b64encode(ETAPA2.encode()).decode() + "'"
CODIF = base64.b64encode(ETAPA1.encode("utf-16-le")).decode()
SHELL = "powershell.exe -nop -w hidden -enc "
DOC = "C:\\Usuarios\\nsalas\\Adjuntos\\Albaran_4471.docm"

cola = "\n".join(["COLA r4", "enviado|nominas_nov.xlsx|412330",
                  "enviado|clientes_2026.xlsx|5873112",
                  "pendiente|contratos.pdf|9120044"]).encode()
url = b"GET /r4/tarea?id=BN-7731&n=96 HTTP/1.1\r\nHost: 203.0.113.77\r\n"

crea(4, 0, "nucleo", "05:58:02")
crea(412, 4, "gestorses.exe", "05:58:04")
crea(588, 412, "servicios.exe", "05:58:05")
crea(604, 412, "credenc.exe", "05:58:05")
crea(880, 588, "svchost.exe", "05:58:07", S32 + "svchost.exe -k red")
crea(936, 588, "svchost.exe", "05:58:07", S32 + "svchost.exe -k local")
crea(1208, 588, "centinela.exe", "05:58:11", carpeta=PRO + "Centinela\\")
crea(2040, 412, "explorer.exe", "06:03:40")
crea(2216, 2040, "gestdoc.exe", "06:05:12", carpeta=PRO + "GestDoc\\",
     parches=[GANCHO, CIEGO], cent=True,
     zonas=[((INY, bytes(iny), 7), dict(fuera=(3,)))],
     hilos=[(2290, INY + 0x1000, "08:16:22")])
jit = bytes.fromhex("b801000000c3").ljust(16, b"\xcc") * 200
crea(2904, 2040, "navegador.exe", "06:20:55", carpeta=PRO + "Navegador\\",
     parches=[GANCHO], cent=True, rango=(300, 900),
     zonas=[((0x2A0000000, jit, 7), {})])
cop = crea(2960, 588, "indice.exe", "06:21:03", fin=ft("10:42:30"),
           rango=(6000, 7600))
crea(3120, 2040, "winword.exe", "08:14:37",
     f'{PRO}Ofimatica\\winword.exe /n "{DOC}"', PRO + "Ofimatica\\",
     parches=[GANCHO], cent=True, rango=(4000, 5900))
PS = crea(3388, 3120, "powershell.exe", "08:16:05", fin=ft("08:16:31"))
falso = crea(4012, 2216, "svchost.exe", "08:17:40",
             S32 + "svchost.exe -k red",
             ruta="C:\\Datos\\Temp\\~t91.tmp", 
             extra=[(PAG - url.index(b"7731") - 3, url),
                    (PAG + 0x200, cola)],
             zonas=[((0x3B0000000, bytes(iny[PAG:2 * PAG]), 3),
                     dict(real=5))],
             hilos=[(4020, 0x3B0000000 + 0x200, "08:17:41")])
crea(4240, 2040, "captura.exe", "10:41:58", "E:\\captura.exe memoria.raw",
     "E:\\")

# --- lista: 4012 desenlazado; 2960 terminó en la captura ---
cab = objeto(b"List", 64)
enl = [p for p in procs if p.pid not in (3388, 4012)]
anillo = [cab] + [p.fis + 40 for p in enl]
for i, a in enumerate(anillo):
    q(a, BASE + anillo[(i + 1) % len(anillo)], BASE + anillo[i - 1])
i = enl.index(cop)         # el anterior se copió antes
q(enl[i + 1].fis + 48, enl[i - 1].va + 40)  # el siguiente, ya reparado
pon(cop.fis - 16, b"Free" + R.randbytes(100))
q(falso.fis + 40, falso.va + 40, falso.va + 40)

tabla = objeto(b"PidT", 16 * len(procs) + 16)
vivos = [p for p in procs if p.pid not in (3388, 2960)]
for i, p in enumerate(vivos):
    q(tabla + i * 16, p.pid, p.va)


# --- controladores y avisos del núcleo ---
def controlador(nombre, semilla):
    m = seguidos(3)
    d = ejecutable(nombre, semilla)
    pon(m * PAG, d)
    f = objeto(b"Driv", 40)
    q(f + 16, BASE + m * PAG, len(d), texto(nombre))
    return f, BASE + m * PAG


cabd = objeto(b"List", 16)
dr = [controlador(n, 200 + i) for i, n in enumerate(
    ["nucleo.sys", "disco.sys", "red.sys", "centinela.sys", "bnflt.sys"])]
anillo = [cabd] + [f for f, _ in dr[:4]]
for i, a in enumerate(anillo):
    q(a, BASE + anillo[(i + 1) % 5], BASE + anillo[i - 1])
q(dr[4][0], 0, 0)
avisos = objeto(b"Cbck", 64)
q(avisos, dr[0][1] + 0x1200, dr[3][1] + 0x1600, dr[4][1] + 0x1000, 0)

# --- conexiones ---
pid = {p.pid: p.va for p in procs}


def conexion(p, lp, rem, rp, h, fin=0):
    f = objeto(b"TcpE", 48)
    q(f, pid[p], lp, rp, ft(h), fin)
    pon(f + 40, bytes([10, 20, 4, 12]) + bytes(map(int, rem.split("."))))


conexion(880, 49688, "10.20.0.5", 389, "05:58:20")
conexion(2904, 50102, "192.0.2.80", 443, "10:31:07")
conexion(3388, 50377, "198.51.100.40", 80, "08:16:09", ft("08:16:12"))
conexion(4012, 50391, "203.0.113.77", 443, "08:18:10")
conexion(1208, 49702, "192.0.2.15", 443, "05:59:01")

# --- valor del registro que solo queda en memoria ---
texto("Usuario\\Run|GestDocSync|" + SHELL + CODIF, b"CMva")
texto("Usuario\\Run|Centinela|" + PRO + "Centinela\\centinela.exe",
      b"CMva")

# --- cabecera global, restos y relleno ---
g = objeto(b"Glob", 80)
pon(g, b"NUCLEO64")
q(g + 8, nucleo, BASE + cab, BASE + cabd, BASE + avisos, BASE + tabla,
  ft("05:57:48"), BASE, 0)
resto = "r4: descarga correcta; id=BN-7731; zona 0x1F0000000 en 2216\n"
pon(marco() * PAG + 0x340, resto.encode())
resto = "PID 3388 " + SHELL + CODIF[:60]
pon(marco() * PAG + 0x9C0, resto.encode("utf-16-le"))
for m in libres[:3000]:
    pon(m * PAG, R.randbytes(PAG))
frases = (b"factura albaran camara palet pedido temperatura muelle "
          b"cliente proveedor lote ").split()
for m in libres[3000:3600]:
    t = b" ".join(R.choice(frases) for _ in range(560))
    pon(m * PAG, t[:PAG].ljust(PAG, b" "))

# --- archivos del expediente ---
(EV / "disco").mkdir(parents=True, exist_ok=True)
(EV / "memoria.raw").write_bytes(ram)
(EV / "pagefile.bin").write_bytes(paginado)
for n, d in disco.items():
    (EV / "disco" / n).write_bytes(d)
cap = dict(
    equipo="BN-CONTA02", herramienta="captura.exe 1.4",
    inicio="2026-12-03T10:42:00Z", segundos=68.0,
    bytes=len(ram), metodo="ascendente",
    rangos=[[0x0, 0xA0000], [0x100000, MARCOS * PAG]],
    reloj_desfase_s=-3.0)
(EV / "captura.json").write_text(
    json.dumps(cap, indent=1, ensure_ascii=False), "utf-8")
prox = ["hora_utc;ip;destino;puerto;subidos;bajados",
        "08:16:12;10.20.4.12;198.51.100.40;80;310;16384",
        "08:18:13;10.20.4.12;203.0.113.77;443;0;0",
        "10:31:10;10.20.4.12;192.0.2.80;443;8120;220114",
        "10:44:02;10.20.4.12;203.0.113.77;443;6391204;20480"]
(EV / "proxy.csv").write_text("\n".join(prox) + "\n", "utf-8")
print("Expediente creado en", EV)
for a in sorted(EV.rglob("*")):
    if a.is_file():
        ruta = a.relative_to(EV).as_posix()
        print(f"  {ruta:26}{a.stat().st_size:>11}")

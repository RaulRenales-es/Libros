# Builds the Salitre file. WARNING: this file contains the solution.
# Everything is harmless: there is no malware here, only look-alike data.
import base64, json, random, struct
from datetime import datetime, timezone
from common import EV, PAG, NX, D, W, P

FRAMES = 8192                                 # 32 MiB of physical memory
BASE = 0xFFFF800000000000     # physical memory as the kernel sees it
R = random.Random(20261203)
ram = bytearray(FRAMES * PAG)
paged_out = bytearray()
free = [m for m in range(16, FRAMES) if not 0xA0 <= m < 0x100]
R.shuffle(free)
disk = {}


def ft(h, seg_extra=0):
    hh, mm, ss = map(int, h.split(":"))
    t = datetime(2026, 12, 3, hh, mm, ss, tzinfo=timezone.utc)
    return int((t.timestamp() + 11644473600 + seg_extra) * 10**7)


def frame(band=None):
    if band:
        m = next(x for x in free if band[0] <= x < band[1])
        free.remove(m)
        return m
    return free.pop()


def consecutive(n):
    m = next(x for x in sorted(free) if x > 2000
             and all(x + i in free for i in range(n)))
    for i in range(n):
        free.remove(m + i)
    return m


def put(fis, data):
    ram[fis:fis + len(data)] = data


def q(fis, *v):
    put(fis, struct.pack(f"<{len(v)}Q", *v))


# --- kernel objects: tag, POOL and size ---
bags = {}


def obj(tag, size, band=None):
    size = (size + 31) & ~15
    key = band or "gen"
    m, pos = bags.get(key, (None, PAG))
    if pos + size > PAG:
        m, pos = frame(band), 0
    bags[key] = (m, pos + size + 16 * R.randrange(1, 9))
    fis = m * PAG + pos
    put(fis, tag + b"POOL" + struct.pack("<Q", size))
    return fis + 16


def wstr(s):
    b = s.encode("utf-16-le")
    return struct.pack("<I", len(b)) + b


def text(s, tag=b"Strn"):
    f = obj(tag, len(wstr(s)))
    put(f, wstr(s))
    return BASE + f


def file_obj(name, deleted=0):
    f = obj(b"File", 8 + len(wstr(name)))
    q(f, deleted)
    put(f + 8, wstr(name))
    return BASE + f


# --- four-level x86-64 page tables ---
def new_table():
    return frame() * PAG


kernel = new_table()
pdpt, pd = new_table(), new_table()
q(kernel + 256 * 8, pdpt | P | W)
q(pdpt, pd | P | W)
for i in range(16):                           # 2 MiB large pages
    q(pd + i * 8, NX | i << 21 | 0x80 | D | W | P)


def map_page(dtb, va, entry):
    t = dtb
    for level in (39, 30, 21):
        pos = t + ((va >> level) & 511) * 8
        e = struct.unpack_from("<Q", ram, pos)[0]
        if not e:
            e = new_table() | 7
            q(pos, e)
        t = e & 0xFFFFFFFFFF000
    q(t + ((va >> 12) & 511) * 8, entry)


def fake_pe(name, seed, pages=3, mensajes=()):
    # PE-shaped: header, pseudo-random code and data
    r = random.Random(seed)
    c = bytearray(PAG)
    c[0:2] = b"MZ"
    c[0x3C] = 0x80
    c[0x80:0x86] = b"PE\0\0\x64\x86"
    struct.pack_into("<HI", c, 0x86, 2, 1764720000 + seed)
    c[0x188:0x190], c[0x1B0:0x1B8] = b".text\0\0\0", b".data\0\0\0"
    enc = bytearray(r.randbytes(PAG * (pages - 2)))
    for k in range(0, len(enc), 0x200):       # typical function prologue
        enc[k:k + 8] = bytes.fromhex("4883ec2848895c24")
    dat = bytearray(PAG)
    dat[:] = b"\0".join(m.encode() for m in mensajes).ljust(PAG, b"\0")
    return bytes(c + enc + dat)


class Process:
    def __init__(s, pid, ppid, name, create, end=0, band=None):
        s.pid, s.fis = pid, obj(b"Proc", 96, band)
        s.va, s.name = BASE + s.fis, name
        s.dtb = new_table()
        q(s.dtb + 256 * 8, pdpt | P | W)
        q(s.fis, s.dtb, pid, ppid, create, end)
        put(s.fis + 72, name.encode()[:15].ljust(16, b"\0"))
        s.regions, s.mods, s.heap = [], [], 0x20000000000 + pid * 0x100000
        s.cursor = s.heap

    def region(s, va, data, prot, kind=0, fref=0, actual=None, frames=None,
             paged=()):
        n = (len(data) + PAG - 1) // PAG
        used = []
        for i in range(n):
            pr, trozo = actual or prot, data[i * PAG:(i + 1) * PAG]
            bits = P | 4 | (W if pr & 2 else 0) | (0 if pr & 4 else NX)
            if i in paged:
                e = len(paged_out) // PAG << 12 | 0x800
                map_page(s.dtb, va + i * PAG, e)
                paged_out.extend(trozo.ljust(PAG, b"\0"))
                continue
            m = frames[i] if frames else frame()
            put(m * PAG, trozo)
            bits |= D if pr & 2 else 0
            map_page(s.dtb, va + i * PAG, m << 12 | bits)
            used.append(m)
        s.regions.append((va, va + n * PAG, prot, kind, fref))
        return used

    def write(s, data):
        # Allocates on the user heap and returns the address
        va, s.cursor = s.cursor, s.cursor + ((len(data) + 15) & ~15)
        s.mem[va - s.heap:va - s.heap + len(data)] = data
        return va

    def prepare(s, cmdline, image, mods, extra=()):
        s.mem = bytearray(2 * PAG)
        peb = s.write(bytes(24))
        o = s.write(wstr(cmdline))
        prv, first = None, 0
        for name, base, size in mods:
            t = s.write(wstr(name))
            e = s.write(struct.pack("<4Q", 0, base, size, t))
            if prv:
                struct.pack_into("<Q", s.mem, prv - s.heap, e)
            first, prv = first or e, e
        struct.pack_into("<3Q", s.mem, 0, image, o, first)
        for x in extra:
            if x[0] is not None:
                s.cursor = s.heap + x[0]
            s.write(x[1])
        s.region(s.heap, bytes(s.mem), 3)
        q(s.fis + 64, peb)

    def close(s):
        def tree(z):
            if not z:
                return 0
            k = len(z) // 2
            f = obj(b"Vad ", 56)
            a, b, prot, kind, fref = z[k]
            q(f, a, b, tree(z[:k]), tree(z[k + 1:]), prot, kind, fref)
            return BASE + f
        q(s.fis + 56, tree(sorted(s.regions)))

    def thread(s, tid, begin, create, end=0):
        f = obj(b"Thrd", 40)
        q(f, tid, s.va, begin, create, end)


# --- modules: image pages are shared between processes ---
S32, PRO = "C:\\System\\", "C:\\Programs\\"
SYS = 0x7FF800000000
IMG = 0x7FF600000000
shared, files = {}, {}


def module(p, path, va, seed, patches=(), pages=3, deleted=0):
    if path not in shared:
        data = fake_pe(path, seed, pages)
        if not deleted:
            disk[path.split("\\")[-1]] = data
        ms = [frame() for _ in range(pages)]
        shared[path] = data, ms
        files[path] = file_obj(path, deleted)
    data, ms = shared[path]
    data, ms = bytearray(data), list(ms)
    for pos, b in patches:                    # private copy on write
        data[pos:pos + len(b)] = b
    for i in {pos // PAG for pos, _ in patches}:
        ms[i] = frame()
    p.region(va, bytes(data), 7, 1, files[path], actual=5, frames=ms)
    return path, va, pages * PAG


HOOK = (0x1400, b"\xe9" + struct.pack("<i", 0x10001000 - 0x1405))
SEN = SYS + 0x10000000
BLIND = (0x1A00, b"\x33\xc0\xc3")             # xor eax,eax; ret

procs = []


def create(pid, ppid, name, h, cmdline=None, folder=S32, end=0, patches=(),
         sen=False, extra=(), band=None, regions=(), threads=(), path=None):
    p = Process(pid, ppid, name, ft(h), end, band)
    procs.append(p)
    if end:
        q(p.fis, 0)
        p.close()
        return p
    img = IMG + pid * 0x100000
    seed = 7 + sum((path or name).encode())
    own = module(p, path or folder + name, img, seed,
                    deleted=bool(path))
    m = [(folder + name,) + own[1:],    # what the process claims
         module(p, S32 + "sysapi.dll", SYS, 4, patches)]
    if sen:
        m.append(module(p, PRO + "Sentinel\\sentinel.dll", SEN, 5))
    p.prepare(cmdline or folder + name, img, m, extra)
    for z in regions:
        p.region(*z[0], **z[1])
    p.thread(pid + 4, img + 0x1000, ft(h, 0.02))
    for tid, start, hh in threads:
        p.thread(tid, start, ft(hh))
    p.close()
    return p


# --- injected content: harmless text ---
CFG = json.dumps({"c2": "203.0.113.77:443", "id": "BN-7731",
                  "interval": 90, "reg_key": "DocManSync",
                  "target": ["*.xlsx", "*.pdf"]}).encode()
iny = bytearray(fake_pe("r4", 99, 4, ["DEMO SALITRE"]))
iny[0:2], iny[0x80:0x84] = bytes(2), bytes(4)  # signatures wiped
pos = 3 * PAG - 60                            # crosses into the fourth page
blob = b"CFG4" + struct.pack("<HB", len(CFG), 0x5A)
blob += bytes(c ^ 0x5A for c in CFG)
iny[pos:pos + len(blob)] = blob
INY = 0x1F0000000

ETAPA2 = "# HARMLESS DEMO" + "\n"
ETAPA2 += "$o='hxxp://download.example/r4'\n"
ETAPA2 += "# allocates RWX in docman.exe and copies r4"
ETAPA1 = "$d='" + base64.b64encode(ETAPA2.encode()).decode() + "'"
CODIF = base64.b64encode(ETAPA1.encode("utf-16-le")).decode()
SHELL = "powershell.exe -nop -w hidden -enc "
DOC = "C:\\Users\\nsalas\\Attachments\\DeliveryNote_4471.docm"

queue = "\n".join(["QUEUE r4", "sent|payroll_nov.xlsx|412330",
                  "sent|customers_2026.xlsx|5873112",
                  "pending|contracts.pdf|9120044"]).encode()
url = b"GET /r4/task?id=BN-7731&n=96 HTTP/1.1\r\nHost: 203.0.113.77\r\n"

create(4, 0, "kernel", "05:58:02")
create(412, 4, "sessmgr.exe", "05:58:04")
create(588, 412, "services.exe", "05:58:05")
create(604, 412, "creds.exe", "05:58:05")
create(880, 588, "svchost.exe", "05:58:07", S32 + "svchost.exe -k net")
create(936, 588, "svchost.exe", "05:58:07", S32 + "svchost.exe -k local")
create(1208, 588, "sentinel.exe", "05:58:11", folder=PRO + "Sentinel\\")
create(2040, 412, "explorer.exe", "06:03:40")
create(2216, 2040, "docman.exe", "06:05:12", folder=PRO + "DocMan\\",
     patches=[HOOK, BLIND], sen=True,
     regions=[((INY, bytes(iny), 7), dict(paged=(3,)))],
     threads=[(2290, INY + 0x1000, "08:16:22")])
jit = bytes.fromhex("b801000000c3").ljust(16, b"\xcc") * 200
create(2904, 2040, "browser.exe", "06:20:55", folder=PRO + "Browser\\",
     patches=[HOOK], sen=True, band=(300, 900),
     regions=[((0x2A0000000, jit, 7), {})])
smear = create(2960, 588, "indexer.exe", "06:21:03", end=ft("10:42:30"),
           band=(6000, 7600))
create(3120, 2040, "winword.exe", "08:14:37",
     f'{PRO}Office\\winword.exe /n "{DOC}"', PRO + "Office\\",
     patches=[HOOK], sen=True, band=(4000, 5900))
PS = create(3388, 3120, "powershell.exe", "08:16:05", end=ft("08:16:31"))
fake = create(4012, 2216, "svchost.exe", "08:17:40",
             S32 + "svchost.exe -k net",
             path="C:\\Data\\Temp\\~t91.tmp", 
             extra=[(PAG - url.index(b"7731") - 3, url),
                    (PAG + 0x200, queue)],
             regions=[((0x3B0000000, bytes(iny[PAG:2 * PAG]), 3),
                     dict(actual=5))],
             threads=[(4020, 0x3B0000000 + 0x200, "08:17:41")])
create(4240, 2040, "capture.exe", "10:41:58", "E:\\capture.exe memoria.raw",
     "E:\\")

# --- process list: 4012 unlinked; 2960 ended during the capture ---
head = obj(b"List", 64)
enl = [p for p in procs if p.pid not in (3388, 4012)]
ring = [head] + [p.fis + 40 for p in enl]
for i, a in enumerate(ring):
    q(a, BASE + ring[(i + 1) % len(ring)], BASE + ring[i - 1])
i = enl.index(smear)         # the previous one was copied earlier
q(enl[i + 1].fis + 48, enl[i - 1].va + 40)  # the next one, already repaired
put(smear.fis - 16, b"Free" + R.randbytes(100))
q(fake.fis + 40, fake.va + 40, fake.va + 40)

table = obj(b"PidT", 16 * len(procs) + 16)
alive = [p for p in procs if p.pid not in (3388, 2960)]
for i, p in enumerate(alive):
    q(table + i * 16, p.pid, p.va)


# --- drivers and kernel callbacks ---
def driver(name, seed):
    m = consecutive(3)
    d = fake_pe(name, seed)
    put(m * PAG, d)
    f = obj(b"Driv", 40)
    q(f + 16, BASE + m * PAG, len(d), text(name))
    return f, BASE + m * PAG


dhead = obj(b"List", 16)
dr = [driver(n, 200 + i) for i, n in enumerate(
    ["kernel.sys", "disk.sys", "net.sys", "sentinel.sys", "bnflt.sys"])]
ring = [dhead] + [f for f, _ in dr[:4]]
for i, a in enumerate(ring):
    q(a, BASE + ring[(i + 1) % 5], BASE + ring[i - 1])
q(dr[4][0], 0, 0)
callbacks = obj(b"Cbck", 64)
q(callbacks, dr[0][1] + 0x1200, dr[3][1] + 0x1600, dr[4][1] + 0x1000, 0)

# --- connections ---
pid = {p.pid: p.va for p in procs}


def connection(p, lp, rem, rp, h, end=0):
    f = obj(b"TcpE", 48)
    q(f, pid[p], lp, rp, ft(h), end)
    put(f + 40, bytes([10, 20, 4, 12]) + bytes(map(int, rem.split("."))))


connection(880, 49688, "10.20.0.5", 389, "05:58:20")
connection(2904, 50102, "192.0.2.80", 443, "10:31:07")
connection(3388, 50377, "198.51.100.40", 80, "08:16:09", ft("08:16:12"))
connection(4012, 50391, "203.0.113.77", 443, "08:18:10")
connection(1208, 49702, "192.0.2.15", 443, "05:59:01")

# --- registry value that survives only in memory ---
text("User\\Run|DocManSync|" + SHELL + CODIF, b"CMva")
text("User\\Run|Sentinel|" + PRO + "Sentinel\\sentinel.exe",
      b"CMva")

# --- global header, leftovers and filler ---
g = obj(b"Glob", 80)
put(g, b"NUCLEO64")
q(g + 8, kernel, BASE + head, BASE + dhead, BASE + callbacks, BASE + table,
  ft("05:57:48"), BASE, 0)
leftover = "r4: download ok; id=BN-7731; region 0x1F0000000 in 2216\n"
put(frame() * PAG + 0x340, leftover.encode())
leftover = "PID 3388 " + SHELL + CODIF[:60]
put(frame() * PAG + 0x9C0, leftover.encode("utf-16-le"))
for m in free[:3000]:
    put(m * PAG, R.randbytes(PAG))
words = (b"invoice delivery chamber palet order temperature dock "
          b"customer supplier batch ").split()
for m in free[3000:3600]:
    t = b" ".join(R.choice(words) for _ in range(560))
    put(m * PAG, t[:PAG].ljust(PAG, b" "))

# --- case files ---
(EV / "disk").mkdir(parents=True, exist_ok=True)
(EV / "memory.raw").write_bytes(ram)
(EV / "pagefile.bin").write_bytes(paged_out)
for n, d in disk.items():
    (EV / "disk" / n).write_bytes(d)
cap = dict(
    host="BN-ACCT02", tool="capture.exe 1.4",
    begin="2026-12-03T10:42:00Z", seconds=68.0,
    bytes=len(ram), method="ascending",
    ranges=[[0x0, 0xA0000], [0x100000, FRAMES * PAG]],
    clock_offset_s=-3.0)
(EV / "capture.json").write_text(
    json.dumps(cap, indent=1, ensure_ascii=False), "utf-8")
prox = ["time_utc;ip;dest;port;up;down",
        "08:16:12;10.20.4.12;198.51.100.40;80;310;16384",
        "08:18:13;10.20.4.12;203.0.113.77;443;0;0",
        "10:31:10;10.20.4.12;192.0.2.80;443;8120;220114",
        "10:44:02;10.20.4.12;203.0.113.77;443;6391204;20480"]
(EV / "proxy.csv").write_text("\n".join(prox) + "\n", "utf-8")
print("Case file created in", EV)
for a in sorted(EV.rglob("*")):
    if a.is_file():
        path = a.relative_to(EV).as_posix()
        print(f"  {path:26}{a.stat().st_size:>11}")

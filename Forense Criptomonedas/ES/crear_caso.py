# Genera el expediente Noria. CONTIENE LA SOLUCIÓN.
# Personas, empresas, importes, precios y cadenas son inventados.
import csv, hashlib, json, random, shutil
from datetime import datetime, timezone
from pathlib import Path
from claves import *

EV = Path("evidencia")
shutil.rmtree(EV, ignore_errors=True)
azar = random.Random(1882)


def seg(t):
    d = datetime.strptime("2026-" + t, "%Y-%m-%d %H:%M")
    return int(d.replace(tzinfo=timezone.utc).timestamp())


def iso(s):
    d = datetime.fromtimestamp(s, timezone.utc)
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def escribe(nombre, c):
    p = EV / nombre
    p.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(c, str):
        c = json.dumps(c, indent=1, ensure_ascii=False) + "\n"
    p.write_bytes(c.encode("utf-8"))


def tabla(nombre, campos, filas):
    t = "\n".join(",".join(map(str, f)) for f in [campos] + filas)
    escribe(nombre, t + "\n")


def h20(t):
    return sha(("noria" + t).encode())[:20]


def b32(t):
    return bech32(h20(t))


def p2sh(t):
    return b58(b"\xc4" + h20(t))


def frase(t):
    e = sha(t.encode())[:16]
    n = int.from_bytes(e, "big") << 4 | sha(e)[0] >> 4
    return [PALABRAS[n >> i & 2047] for i in range(121, -1, -11)]


# --- Las dos frases semilla ---
SW, SB = frase("telares noria"), frase("bruno noria")
MW, MB = maestra(SW), maestra(SB)
CW, CB = deriva(MW, "84'/1'/0'"), deriva(MB, "84'/1'/0'")
VW = vpub(CW, deriva(MW, "84'/1'"), 2**31)


def w(r):
    return dir_btc(por(deriva(CW, r)[0]))


def b(r):
    return dir_btc(por(deriva(CB, r)[0]))


EMP = dir_eth(por(deriva(MW, "44'/60'/0'/0/0")[0]))

D1, CAL, D9 = p2sh("deposito"), p2sh("caliente"), p2sh("otro cliente")
PAS, ARL, IRE = b32("pasarela"), b32("arlanza"), b32("irene")
CUST = b32("custodia")

# --- Bitcoin ---
ALT, COSTE, TXS = {}, {}, []


def paga(nombre, t, alto, ent, sal, memo=None):
    vin = []
    for (i, n) in ent:
        o = ALT[i]["vout"][n]
        vin.append({"txid": ALT[i]["txid"], "vout": n, "prevout": dict(o)})
    vout = [{"scriptpubkey_address": d, "value": v} for d, v in sal]
    if memo:
        vout.append({"scriptpubkey_type": "op_return",
                     "scriptpubkey": "6a" + bytes([len(memo)]).hex()
                     + memo.encode().hex(), "value": 0})
    suma_ent = sum(x["prevout"]["value"] for x in vin)
    x = {"vin": vin, "vout": vout,
         "fee": suma_ent - sum(o["value"] for o in vout) if vin else 0,
         "status": {"confirmed": True, "block_height": alto,
                    "block_time": seg(t)}}
    # El txid del caso es un hash de este JSON, no del formato binario
    x["txid"] = sha2(json.dumps(x, sort_keys=True).encode()).hex()
    ALT[nombre] = x
    TXS.append(x)


# Fondos previos, sin entradas para no alargar el caso
for n, t, a, d, v in (
        ("d1", "09-02 09:12", 900011, w("0/0"), 80000000),
        ("d2", "09-11 15:40", 900420, w("0/1"), 65000000),
        ("d3", "09-22 10:05", 900905, w("0/2"), 40000000),
        ("c9", "10-15 07:30", 904102, D9, 51200000),
        ("x1", "10-10 12:00", 903400, b32("x1"), 23700000),
        ("x2", "10-11 08:21", 903522, b32("x2"), 10480000),
        ("x3", "10-12 19:44", 903736, b32("x3"), 71250000)):
    paga(n, t, a, [], [(d, v)])

paga("prov", "10-01 11:20", 902120, [("d3", 0)],
     [(ARL, 5317422), (w("1/0"), 34680000)])
paga("robo", "10-14 00:17", 903902, [("d1", 0), ("d2", 0), ("prov", 1)],
     [(b("0/0"), 179675880)])
paga("p1", "10-14 01:55", 903911, [("robo", 0)],
     [(D1, 30000000), (b("1/0"), 149674470)])
paga("p2", "10-14 03:30", 903920, [("p1", 1)],
     [(b("1/1"), 119673060), (D1, 30000000)])
K1, K2, D2 = (tron(h20(x)) for x in ("k1", "k2", "darsena"))
paga("p3", "10-14 05:48", 903934, [("p2", 0)],
     [(PAS, 60000000), (b("1/2"), 59671650)], "=:TRON.USDT:" + K1)
paga("barre", "10-15 09:10", 904111, [("p1", 0), ("p2", 1), ("c9", 0)],
     [(CAL, 111195500)])
paga("ret", "10-16 10:02", 904255, [("barre", 0)],
     [(p2sh("cliente2"), 25510000), (IRE, 12030000), (CAL, 73652300)])
paga("mez", "10-17 20:36", 904450,
     [("x1", 0), ("p3", 1), ("ret", 1), ("x3", 0), ("x2", 0)],
     [(b32("m1"), 10000000), (b32("m2"), 10000000), (b("0/1"), 10000000),
      (b32("m4"), 10000000), (b32("m5"), 10000000),
      (b32("v1"), 13698000), (b("1/3"), 49669650), (b32("v2"), 2028000),
      (b32("v3"), 61248000), (b32("v4"), 478000)])
paga("inc1", "11-18 09:26", 909011, [("mez", 6)],
     [(CUST, 100000), (b("1/4"), 49567850)])
paga("inc2", "11-18 10:14", 909016, [("inc1", 1), ("mez", 2)],
     [(CUST, 59565250)])
orden = sorted(TXS, key=lambda x: x["txid"])
escribe("btc/transacciones.json", orden)


# --- Siete bloques enlazados desde el de la sustracción ---
def merkle(hojas, i):
    prueba = []
    while len(hojas) > 1:
        if len(hojas) % 2:
            hojas = hojas + [hojas[-1]]
        prueba.append(hojas[i ^ 1].hex())
        hojas = [sha2(hojas[j] + hojas[j+1])
                 for j in range(0, len(hojas), 2)]
        i //= 2
    return hojas[0], prueba


robo = bytes.fromhex(ALT["robo"]["txid"])
previo, cab = sha(b"bloque 903901"), []
for k in range(7):
    hojas = [sha(f"tx {k} {j}".encode()) for j in range(11)]
    if k == 0:
        hojas[5] = robo
    raiz, prueba = merkle(hojas, 5)
    if k == 0:
        PRUEBA = {"txid": robo.hex(), "pos": 5, "merkle": prueba}
    t = seg("10-14 00:17") + [0, 560, 1490, 1420, 2600, 2950, 3700][k]
    n = 0
    while True:
        c = ((4).to_bytes(4, "little") + previo + raiz
             + t.to_bytes(4, "little") + bytes.fromhex("ffff001f")
             + n.to_bytes(4, "little"))
        if sha2(c)[::-1] < bytes.fromhex("0000ffff"):
            break
        n += 1
    previo = sha2(c)
    cab.append({"altura": 903902 + k, "hex": c.hex()})
escribe("btc/cabeceras.json",
        {"cabeceras": cab, "prueba": PRUEBA})

# --- Ethereum ---
USDT, FALSO = eip55(h20("usdt")), eip55(h20("usdt falso"))
ARE, LAD = eip55(h20("arlanza eth")), eip55(h20("0xL"))
DEX, ATA = eip55(h20("dex")), eip55(h20("atacante"))
CEX, D3 = eip55(h20("cambrea eth")), eip55(h20("deposito eth"))
EMISOR = eip55(h20("emisor"))
GEM = eip55(bytes.fromhex(ARE[2:6].lower() + h20("0xG").hex()[4:36]
                          + ARE[-4:].lower()))
TRA = "0x" + keccak(b"Transfer(address,address,uint256)").hex()
APR = "0x" + keccak(b"Approval(address,address,uint256)").hex()
BLO = "0x" + keccak(b"AddedBlackList(address)").hex()
REC = []


def pal(x):
    x = int(x, 16) if isinstance(x, str) else x
    return "0x" + f"{x:064x}"


def eth(t, de, a, regs=(), valor=0):
    i = len(REC)
    REC.append({"transactionHash": "0x" + sha(f"eth {i}".encode()).hex(),
                "blockNumber": hex(25000000 + (seg(t) - seg("09-15 00:00"))
                                   // 12),
                "blockTimestamp": hex(seg(t)), "from": de, "to": a,
                "value": hex(valor), "status": "0x1",
                "logs": [{"address": c, "topics": tp, "data": d}
                         for c, tp, d in regs]})


def mueve(c, de, a, v):
    return c, [TRA, pal(de), pal(a)], pal(int(v * 10**6))


eth("09-15 08:30", CEX, USDT, [mueve(USDT, CEX, EMP, 68000)])
eth("09-15 08:41", CEX, EMP, valor=4 * 10**16)
eth("09-20 16:12", EMP, USDT,
    [(USDT, [APR, pal(EMP), pal(DEX)], pal(2**256 - 1))])
eth("10-02 09:15", EMP, USDT, [mueve(USDT, EMP, ARE, 4000)])
eth("10-02 09:18", ATA, FALSO, [mueve(USDT, EMP, GEM, 0),
                                mueve(FALSO, EMP, GEM, 4000)])
eth("10-09 10:47", EMP, USDT, [mueve(USDT, EMP, GEM, 12500)])
eth("10-13 19:02", CEX, LAD, valor=5 * 10**16)
eth("10-14 00:21", EMP, USDT, [mueve(USDT, EMP, LAD, 51500)])
eth("10-15 06:33", LAD, USDT, [mueve(USDT, LAD, D3, 20000)])
eth("10-20 15:05", EMISOR, USDT, [(USDT, [BLO], pal(LAD))])
escribe("eth/recibos.json", REC)
escribe("eth/tokens.json", {USDT: {"symbol": "USDT", "decimals": 6}})

# --- TRON: el pago de la pasarela entre otros muchos ---
filas = [[iso(seg("10-12 09:00")), tron(h20("otro")), K1, "20000.00"]]
for i in range(600):
    s = seg("10-14 00:00") + int(azar.random() * 86400)
    v = 10 ** (2 + 3.3 * azar.random())
    filas.append([iso(s), tron(h20(f"a{i}")), tron(h20(f"z{i}")),
                  f"{v:.2f}"])
filas += [[iso(seg("10-14 06:31")), tron(h20("pasarela")), K1, "54920.84"],
          [iso(seg("10-14 12:22")), tron(h20("otro")), K1, "15000.00"],
          [iso(seg("10-14 18:10")), K1, D2, "30000.00"],
          [iso(seg("10-15 09:00")), K1, K2, "25000.00"]]
tabla("tron/transferencias.csv",
      ["hora", "de", "a", "usdt"],
      sorted(filas))

# --- Papel del cajón: la séptima palabra está manchada ---
escribe("papel/transcripcion.json",
        {"palabras": SW[:6] + [None] + SW[7:],
         "direccion_conocida": w("0/0")})

# --- Portátil BL-07 ---
EQ = "equipo/"
mala = b("0/0")[:-1] + ("q" if b("0/0")[-1] != "q" else "p")
escribe(EQ + "notas.txt", "Lista compra: pan, arroz, pilas\nllamar a Telares (lunes)\n"
    + "river table orange window garden music paper doctor winter bridge"
    + " coffee simple\n" + K1 + "\n" + mala + "\n")
escribe(EQ + "recuperado_0412.txt",
        "\x00\x00fe01 " + " ".join(SB) + "\n" + b("0/0") + "\n")
escribe(EQ + "telares.wallet", {
    "wallet_type": "standard", "seed_version": 59,
    "creado": "2026-10-06T19:12:40Z",
    "keystore": {"type": "bip32", "xpub": VW, "xprv": None,
                 "derivation": "m/84'/1'/0'"},
    "labels": {w("0/1"): "esperar al ingreso grande"}})
tabla(EQ + "historial.csv",
      ["hora", "url", "titulo"],
      [["2026-10-06T19:03:11Z", "https://electrum.example/download",
        "Download"],
       ["2026-10-06T19:09:52Z",
        "https://search.example/?q=watch+only+wallet+seed", "Search"],
       ["2026-10-13T18:55:20Z", "https://cambrea.example/login",
        "Cambrea"],
       ["2026-10-14T00:31:07Z",
        "https://explorer.example/testnet/tx/" + ALT["robo"]["txid"],
        "Transaction"]])

# --- Respuesta del proveedor Cambrea ---
CA = "cambrea/"
tabla(CA + "cuentas.csv",
      ["cuenta", "titular", "alta",
       "depositos"],
      [["88213", "Nadia Roca", "2026-09-28", f"{D1} {D3}"],
       ["41877", "Irene Sanjuán", "2023-03-14", p2sh("irene dep")],
       ["60502", "(no facilitado)", "2024-11-02", D9]])
tabla(CA + "movimientos.csv",
      ["hora", "cuenta", "tipo",
       "activo", "importe", "txid"],
      [["2026-10-13T19:01:30Z", 88213, "retirada", "ETH",
        "0.05", REC[6]["transactionHash"]],
       ["2026-10-14T02:20:00Z", 88213, "ingreso", "BTC",
        "0.30000000", ALT["p1"]["txid"]],
       ["2026-10-14T03:55:00Z", 88213, "ingreso", "BTC",
        "0.30000000", ALT["p2"]["txid"]],
       ["2026-10-15T06:36:00Z", 88213, "ingreso", "USDT",
        "20000.00", REC[8]["transactionHash"]],
       ["2026-10-16T09:58:00Z", 41877, "retirada", "BTC",
        "0.12030000", ALT["ret"]["txid"]],
       ["2026-10-16T17:40:00Z", 88213, "transferencia",
        "EUR", "24000.00", "-"]])
tabla(CA + "accesos.csv",
      ["hora", "cuenta", "ip"],
      [["2026-09-28T16:20:11Z", 88213, "192.0.2.44"],
       ["2026-10-13T18:56:02Z", 88213, "198.51.100.23"],
       ["2026-10-14T01:40:37Z", 88213, "198.51.100.23"],
       ["2026-10-15T06:20:45Z", 88213, "198.51.100.23"],
       ["2026-10-16T09:51:19Z", 41877, "203.0.113.80"],
       ["2026-10-16T17:31:58Z", 88213, "192.0.2.44"]])

# --- Lo que aporta la empresa ---
tabla("empresa/soporte.csv",
      ["inicio", "tecnico", "ip"],
      [["2026-09-21T10:02:00Z", "Bruno Leiva", "198.51.100.23"],
       ["2026-10-05T15:30:00Z", "Bruno Leiva", "198.51.100.23"],
       ["2026-10-12T08:45:00Z", "Bruno Leiva", "198.51.100.23"]])
escribe("empresa/orden_trabajo.txt", ("Orden 2026-118. Técnico: Bruno Leiva.\n"
    "6-10-2026, de 11:40 a 13:05 (hora de Madrid).\n"
    "Cambio de disco en el despacho de I. Sanjuán.\n"))
escribe("empresa/informe_rescatacoin.txt", ("RESCATACOIN. Informe de trazabilidad. Fiabilidad: 99,9 %.\n"
    "1. Los fondos llegan a la cartera personal de Irene Sanjuán:\n"
    f"   {IRE}\n"
    "2. Esa cartera y la del ladrón son del mismo dueño (clúster 1).\n"
    "3. Pérdida total: 1,7968 BTC y 64.000 USDT, misma autoría.\n"))

# --- Etiquetas, precios y acta ---
ZF = "segun Cambrea"
tabla("direcciones.csv",
      ["direccion", "etiqueta",
       "fuente"],
      [[D1, "Cambrea cuenta 88213", ZF],
       [D9, "Cambrea cuenta 60502", ZF],
       [CAL, "Cambrea común", ZF],
       [PAS, "Pasarela", "web del servicio"],
       [ARL, "Tintes Arlanza", "factura"],
       [IRE, "Irene (personal)",
        "declaracion"],
       [CUST, "Custodia judicial",
        "resolucion"]])
tabla("precios.csv",
      ["fecha", "motivo", "btc_eur", "usdt_eur"],
      [["2026-10-14", "sustraccion", 79300, 0.86],
       ["2026-11-18", "incautacion", 71450, 0.87],
       ["2026-12-15", "informe", 84900, 0.85]])
escribe("acta_incautacion.json",
        {"destino": CUST,
         "prueba": ALT["inc1"]["txid"],
         "total": ALT["inc2"]["txid"],
         "saldo_declarado": 59669650})
print(len([x for x in EV.rglob("*") if x.is_file()]), "archivos en", EV)

# Generates the Noria case file. IT CONTAINS THE SOLUTION.
# People, companies, amounts, prices and chains are invented.
import csv, hashlib, json, random, shutil
from datetime import datetime, timezone
from pathlib import Path
from keys import *

EV = Path("evidence")
shutil.rmtree(EV, ignore_errors=True)
rng = random.Random(1882)


def secs(t):
    d = datetime.strptime("2026-" + t, "%Y-%m-%d %H:%M")
    return int(d.replace(tzinfo=timezone.utc).timestamp())


def iso(s):
    d = datetime.fromtimestamp(s, timezone.utc)
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def write(name, c):
    p = EV / name
    p.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(c, str):
        c = json.dumps(c, indent=1, ensure_ascii=False) + "\n"
    p.write_bytes(c.encode("utf-8"))


def table(name, fields, rows):
    t = "\n".join(",".join(map(str, f)) for f in [fields] + rows)
    write(name, t + "\n")


def h20(t):
    return sha(("noria" + t).encode())[:20]


def b32(t):
    return bech32(h20(t))


def p2sh(t):
    return b58(b"\xc4" + h20(t))


def phrase(t):
    e = sha(t.encode())[:16]
    n = int.from_bytes(e, "big") << 4 | sha(e)[0] >> 4
    return [WORDS[n >> i & 2047] for i in range(121, -1, -11)]


# --- The two seed phrases ---
SW, SB = phrase("telares noria"), phrase("bruno noria")
MW, MB = master(SW), master(SB)
CW, CB = derive(MW, "84'/1'/0'"), derive(MB, "84'/1'/0'")
VW = vpub(CW, derive(MW, "84'/1'"), 2**31)


def w(r):
    return btc_addr(mul(derive(CW, r)[0]))


def b(r):
    return btc_addr(mul(derive(CB, r)[0]))


COMP = eth_addr(mul(derive(MW, "44'/60'/0'/0/0")[0]))

D1, POOL, D9 = p2sh("deposito"), p2sh("caliente"), p2sh("other cliente")
BRIDGE, ARL, IRE = b32("pasarela"), b32("arlanza"), b32("irene")
CUST = b32("custodia")

# --- Bitcoin ---
BY_NAME, COST, TXS = {}, {}, []


def pay(name, t, height, ins, outs, memo=None):
    vin = []
    for (i, n) in ins:
        o = BY_NAME[i]["vout"][n]
        vin.append({"txid": BY_NAME[i]["txid"], "vout": n, "prevout": dict(o)})
    vout = [{"scriptpubkey_address": d, "value": v} for d, v in outs]
    if memo:
        vout.append({"scriptpubkey_type": "op_return",
                     "scriptpubkey": "6a" + bytes([len(memo)]).hex()
                     + memo.encode().hex(), "value": 0})
    total_in = sum(x["prevout"]["value"] for x in vin)
    x = {"vin": vin, "vout": vout,
         "fee": total_in - sum(o["value"] for o in vout) if vin else 0,
         "status": {"confirmed": True, "block_height": height,
                    "block_time": secs(t)}}
    # The txid in the case is a hash of this JSON, not of the binary form
    x["txid"] = sha2(json.dumps(x, sort_keys=True).encode()).hex()
    BY_NAME[name] = x
    TXS.append(x)


# Earlier funds, with no inputs so as not to lengthen the case
for n, t, a, d, v in (
        ("d1", "09-02 09:12", 900011, w("0/0"), 80000000),
        ("d2", "09-11 15:40", 900420, w("0/1"), 65000000),
        ("d3", "09-22 10:05", 900905, w("0/2"), 40000000),
        ("c9", "10-15 07:30", 904102, D9, 51200000),
        ("x1", "10-10 12:00", 903400, b32("x1"), 23700000),
        ("x2", "10-11 08:21", 903522, b32("x2"), 10480000),
        ("x3", "10-12 19:44", 903736, b32("x3"), 71250000)):
    pay(n, t, a, [], [(d, v)])

pay("prov", "10-01 11:20", 902120, [("d3", 0)],
     [(ARL, 5317422), (w("1/0"), 34680000)])
pay("theft", "10-14 00:17", 903902, [("d1", 0), ("d2", 0), ("prov", 1)],
     [(b("0/0"), 179675880)])
pay("p1", "10-14 01:55", 903911, [("theft", 0)],
     [(D1, 30000000), (b("1/0"), 149674470)])
pay("p2", "10-14 03:30", 903920, [("p1", 1)],
     [(b("1/1"), 119673060), (D1, 30000000)])
K1, K2, D2 = (tron(h20(x)) for x in ("k1", "k2", "darsena"))
pay("p3", "10-14 05:48", 903934, [("p2", 0)],
     [(BRIDGE, 60000000), (b("1/2"), 59671650)], "=:TRON.USDT:" + K1)
pay("barre", "10-15 09:10", 904111, [("p1", 0), ("p2", 1), ("c9", 0)],
     [(POOL, 111195500)])
pay("ret", "10-16 10:02", 904255, [("barre", 0)],
     [(p2sh("cliente2"), 25510000), (IRE, 12030000), (POOL, 73652300)])
pay("mix", "10-17 20:36", 904450,
     [("x1", 0), ("p3", 1), ("ret", 1), ("x3", 0), ("x2", 0)],
     [(b32("m1"), 10000000), (b32("m2"), 10000000), (b("0/1"), 10000000),
      (b32("m4"), 10000000), (b32("m5"), 10000000),
      (b32("v1"), 13698000), (b("1/3"), 49669650), (b32("v2"), 2028000),
      (b32("v3"), 61248000), (b32("v4"), 478000)])
pay("inc1", "11-18 09:26", 909011, [("mix", 6)],
     [(CUST, 100000), (b("1/4"), 49567850)])
pay("inc2", "11-18 10:14", 909016, [("inc1", 1), ("mix", 2)],
     [(CUST, 59565250)])
order = sorted(TXS, key=lambda x: x["txid"])
write("btc/transactions.json", order)


# --- Seven linked blocks starting at the one with the theft ---
def merkle(leaves, i):
    proof = []
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves = leaves + [leaves[-1]]
        proof.append(leaves[i ^ 1].hex())
        leaves = [sha2(leaves[j] + leaves[j+1])
                 for j in range(0, len(leaves), 2)]
        i //= 2
    return leaves[0], proof


theft = bytes.fromhex(BY_NAME["theft"]["txid"])
prev, heads = sha(b"bloque 903901"), []
for k in range(7):
    leaves = [sha(f"tx {k} {j}".encode()) for j in range(11)]
    if k == 0:
        leaves[5] = theft
    root, proof = merkle(leaves, 5)
    if k == 0:
        PROOF = {"txid": theft.hex(), "pos": 5, "merkle": proof}
    t = secs("10-14 00:17") + [0, 560, 1490, 1420, 2600, 2950, 3700][k]
    n = 0
    while True:
        c = ((4).to_bytes(4, "little") + prev + root
             + t.to_bytes(4, "little") + bytes.fromhex("ffff001f")
             + n.to_bytes(4, "little"))
        if sha2(c)[::-1] < bytes.fromhex("0000ffff"):
            break
        n += 1
    prev = sha2(c)
    heads.append({"height": 903902 + k, "hex": c.hex()})
write("btc/headers.json",
        {"headers": heads, "proof": PROOF})

# --- Ethereum ---
USDT, FAKE = eip55(h20("usdt")), eip55(h20("usdt falso"))
ARE, THIEF = eip55(h20("arlanza eth")), eip55(h20("0xL"))
DEX, ATTACKER = eip55(h20("dex")), eip55(h20("atacante"))
CEX, D3 = eip55(h20("cambrea eth")), eip55(h20("deposito eth"))
ISSUER = eip55(h20("emisor"))
TWIN = eip55(bytes.fromhex(ARE[2:6].lower() + h20("0xG").hex()[4:36]
                          + ARE[-4:].lower()))
TRA = "0x" + keccak(b"Transfer(address,address,uint256)").hex()
APR = "0x" + keccak(b"Approval(address,address,uint256)").hex()
BLO = "0x" + keccak(b"AddedBlackList(address)").hex()
REC = []


def words(x):
    x = int(x, 16) if isinstance(x, str) else x
    return "0x" + f"{x:064x}"


def eth(t, src, a, logs=(), value=0):
    i = len(REC)
    REC.append({"transactionHash": "0x" + sha(f"eth {i}".encode()).hex(),
                "blockNumber": hex(25000000 + (secs(t) - secs("09-15 00:00"))
                                   // 12),
                "blockTimestamp": hex(secs(t)), "from": src, "to": a,
                "value": hex(value), "status": "0x1",
                "logs": [{"address": c, "topics": tp, "data": d}
                         for c, tp, d in logs]})


def move(c, src, a, v):
    return c, [TRA, words(src), words(a)], words(int(v * 10**6))


eth("09-15 08:30", CEX, USDT, [move(USDT, CEX, COMP, 68000)])
eth("09-15 08:41", CEX, COMP, value=4 * 10**16)
eth("09-20 16:12", COMP, USDT,
    [(USDT, [APR, words(COMP), words(DEX)], words(2**256 - 1))])
eth("10-02 09:15", COMP, USDT, [move(USDT, COMP, ARE, 4000)])
eth("10-02 09:18", ATTACKER, FAKE, [move(USDT, COMP, TWIN, 0),
                                move(FAKE, COMP, TWIN, 4000)])
eth("10-09 10:47", COMP, USDT, [move(USDT, COMP, TWIN, 12500)])
eth("10-13 19:02", CEX, THIEF, value=5 * 10**16)
eth("10-14 00:21", COMP, USDT, [move(USDT, COMP, THIEF, 51500)])
eth("10-15 06:33", THIEF, USDT, [move(USDT, THIEF, D3, 20000)])
eth("10-20 15:05", ISSUER, USDT, [(USDT, [BLO], words(THIEF))])
write("eth/receipts.json", REC)
write("eth/tokens.json", {USDT: {"symbol": "USDT", "decimals": 6}})

# --- TRON: the bridge payout among many others ---
rows = [[iso(secs("10-12 09:00")), tron(h20("other")), K1, "20000.00"]]
for i in range(600):
    s = secs("10-14 00:00") + int(rng.random() * 86400)
    v = 10 ** (2 + 3.3 * rng.random())
    rows.append([iso(s), tron(h20(f"a{i}")), tron(h20(f"z{i}")),
                  f"{v:.2f}"])
rows += [[iso(secs("10-14 06:31")), tron(h20("pasarela")), K1, "54920.84"],
          [iso(secs("10-14 12:22")), tron(h20("other")), K1, "15000.00"],
          [iso(secs("10-14 18:10")), K1, D2, "30000.00"],
          [iso(secs("10-15 09:00")), K1, K2, "25000.00"]]
table("tron/transfers.csv",
      ["time", "from", "to", "usdt"],
      sorted(rows))

# --- Paper from the drawer: the seventh word is stained ---
write("paper/transcript.json",
        {"words": SW[:6] + [None] + SW[7:],
         "known_address": w("0/0")})

# --- Laptop BL-07 ---
EQ = "laptop/"
bad = b("0/0")[:-1] + ("q" if b("0/0")[-1] != "q" else "p")
write(EQ + "notes.txt", "Shopping: bread, rice, batteries\ncall Telares (Monday)\n"
    + "river table orange window garden music paper doctor winter bridge"
    + " coffee simple\n" + K1 + "\n" + bad + "\n")
write(EQ + "recovered_0412.txt",
        "\x00\x00fe01 " + " ".join(SB) + "\n" + b("0/0") + "\n")
write(EQ + "telares.wallet", {
    "wallet_type": "standard", "seed_version": 59,
    "created": "2026-10-06T19:12:40Z",
    "keystore": {"type": "bip32", "xpub": VW, "xprv": None,
                 "derivation": "m/84'/1'/0'"},
    "labels": {w("0/1"): "wait for the big deposit"}})
table(EQ + "history.csv",
      ["time", "url", "title"],
      [["2026-10-06T19:03:11Z", "https://electrum.example/download",
        "Download"],
       ["2026-10-06T19:09:52Z",
        "https://search.example/?q=watch+only+wallet+seed", "Search"],
       ["2026-10-13T18:55:20Z", "https://cambrea.example/login",
        "Cambrea"],
       ["2026-10-14T00:31:07Z",
        "https://explorer.example/testnet/tx/" + BY_NAME["theft"]["txid"],
        "Transaction"]])

# --- Reply from the provider Cambrea ---
CA = "cambrea/"
table(CA + "accounts.csv",
      ["account", "holder", "opened",
       "deposits"],
      [["88213", "Nadia Roca", "2026-09-28", f"{D1} {D3}"],
       ["41877", "Irene Sanjuán", "2023-03-14", p2sh("irene dep")],
       ["60502", "(withheld)", "2024-11-02", D9]])
table(CA + "movements.csv",
      ["time", "account", "type",
       "asset", "amount", "txid"],
      [["2026-10-13T19:01:30Z", 88213, "withdrawal", "ETH",
        "0.05", REC[6]["transactionHash"]],
       ["2026-10-14T02:20:00Z", 88213, "deposit", "BTC",
        "0.30000000", BY_NAME["p1"]["txid"]],
       ["2026-10-14T03:55:00Z", 88213, "deposit", "BTC",
        "0.30000000", BY_NAME["p2"]["txid"]],
       ["2026-10-15T06:36:00Z", 88213, "deposit", "USDT",
        "20000.00", REC[8]["transactionHash"]],
       ["2026-10-16T09:58:00Z", 41877, "withdrawal", "BTC",
        "0.12030000", BY_NAME["ret"]["txid"]],
       ["2026-10-16T17:40:00Z", 88213, "transfer",
        "EUR", "24000.00", "-"]])
table(CA + "logins.csv",
      ["time", "account", "ip"],
      [["2026-09-28T16:20:11Z", 88213, "192.0.2.44"],
       ["2026-10-13T18:56:02Z", 88213, "198.51.100.23"],
       ["2026-10-14T01:40:37Z", 88213, "198.51.100.23"],
       ["2026-10-15T06:20:45Z", 88213, "198.51.100.23"],
       ["2026-10-16T09:51:19Z", 41877, "203.0.113.80"],
       ["2026-10-16T17:31:58Z", 88213, "192.0.2.44"]])

# --- What the company provides ---
table("company/support.csv",
      ["start", "technician", "ip"],
      [["2026-09-21T10:02:00Z", "Bruno Leiva", "198.51.100.23"],
       ["2026-10-05T15:30:00Z", "Bruno Leiva", "198.51.100.23"],
       ["2026-10-12T08:45:00Z", "Bruno Leiva", "198.51.100.23"]])
write("company/work_order.txt", ("Order 2026-118. Technician: Bruno Leiva.\n"
    "6 October 2026, 11:40 to 13:05 (Madrid time).\n"
    "Disk replacement in the office of I. Sanjuán.\n"))
write("company/rescatacoin_report.txt", ("RESCATACOIN. Tracing report. Reliability: 99.9%.\n"
    "1. The funds reach Irene Sanjuán's personal wallet:\n"
    f"   {IRE}\n"
    "2. That wallet and the thief's have the same owner (cluster 1).\n"
    "3. Total loss: 1.7968 BTC and 64,000 USDT, same author.\n"))

# --- Labels, prices and seizure record ---
ZF = "per Cambrea"
table("addresses.csv",
      ["address", "label",
       "source"],
      [[D1, "Cambrea account 88213", ZF],
       [D9, "Cambrea account 60502", ZF],
       [POOL, "Cambrea pooled", ZF],
       [BRIDGE, "Bridge", "service website"],
       [ARL, "Arlanza Dyes", "invoice"],
       [IRE, "Irene (personal)",
        "statement"],
       [CUST, "Court custody",
        "court order"]])
table("prices.csv",
      ["date", "reason", "btc_eur", "usdt_eur"],
      [["2026-10-14", "theft", 79300, 0.86],
       ["2026-11-18", "seizure", 71450, 0.87],
       ["2026-12-15", "report", 84900, 0.85]])
write("seizure_record.json",
        {"destination": CUST,
         "test": BY_NAME["inc1"]["txid"],
         "total": BY_NAME["inc2"]["txid"],
         "declared_balance": 59669650})
print(len([x for x in EV.rglob("*") if x.is_file()]), "files in", EV)

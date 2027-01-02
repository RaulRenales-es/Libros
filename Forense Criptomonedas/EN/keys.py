# Keys and addresses for Bitcoin, Ethereum and TRON. Standard library only.
# For teaching: do not use it to hold money, it does not protect keys in memory.
import hashlib, hmac
from pathlib import Path

P = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
WORDS = Path(__file__).with_name("bip39.txt").read_text().split()


def sha(b):
    return hashlib.sha256(b).digest()


def sha2(b):
    return sha(sha(b))


# --- secp256k1 curve ---
def add(a, b):
    if a is None or b is None:
        return a or b
    if a[0] == b[0] and (a[1] + b[1]) % P == 0:
        return None
    if a == b:
        m = 3 * a[0] * a[0] * pow(2 * a[1], -1, P) % P
    else:
        m = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (m * m - a[0] - b[0]) % P
    return x, (m * (a[0] - x) - a[1]) % P


def mul(k, q=G):
    r = None
    while k:
        if k & 1:
            r = add(r, q)
        q, k = add(q, q), k >> 1
    return r


def compress(q):
    return bytes([2 + (q[1] & 1)]) + q[0].to_bytes(32, "big")


def expand(b):
    x = int.from_bytes(b[1:], "big")
    y = pow(x**3 + 7, (P + 1) // 4, P)
    return x, y if y & 1 == b[0] & 1 else P - y


# --- Hash functions that hashlib does not always include ---
def ripemd160(m):
    perm = [7, 4, 13, 1, 10, 6, 15, 3, 12, 0, 9, 5, 2, 14, 11, 8]
    shifts = ["BEFC5879BDEF6798", "CDBF6997CFBD7877", "DFEB7768DEDC5569",
             "EBCE8655FCFE9986", "FCDD9586EBCB8655"]
    K1 = [0, 0x5A827999, 0x6ED9EBA1, 0x8F1BBCDC, 0xA953FD4E]
    K2 = [0x50A28BE6, 0x5C4DD124, 0x6D703EF3, 0x7A6D76E9, 0]
    f = [lambda x, y, z: x ^ y ^ z,
         lambda x, y, z: (x & y) | (~x & z),
         lambda x, y, z: (x | ~y) ^ z,
         lambda x, y, z: (x & z) | (y & ~z),
         lambda x, y, z: x ^ (y | ~z)]
    M = 0xFFFFFFFF
    rot = lambda x, n: ((x << n) | (x >> (32 - n))) & M
    h = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0]
    length = (8 * len(m)).to_bytes(8, "little")
    m += b"\x80" + bytes(-(len(m) + 9) % 64) + length
    for p in range(0, len(m), 64):
        X = [int.from_bytes(m[p+i:p+i+4], "little") for i in range(0, 64, 4)]
        sides = []
        for r, K, order in ((list(range(16)), K1, range(5)),
                            ([(9*i + 5) % 16 for i in range(16)], K2,
                             range(4, -1, -1))):
            a, b, c, d, e = h
            for j, n in enumerate(order):
                for w in r:
                    t = (a + f[n](b, c, d) + X[w] + K[j]) & M
                    t = (rot(t, int(shifts[j][w], 16)) + e) & M
                    a, e, d, c, b = e, d, rot(c, 10), b, t
                r = [perm[w] for w in r]
            sides.append((a, b, c, d, e))
        u, v = sides
        h = [(h[(i+1) % 5] + u[(i+2) % 5] + v[(i+3) % 5]) & M
             for i in range(5)]
    return b"".join(x.to_bytes(4, "little") for x in h)


def keccak(m):
    M = 2**64 - 1
    rot = lambda x, n: ((x << n) | (x >> (64 - n))) & M if n else x
    m += b"\x01" + bytes(-(len(m) + 1) % 136)
    m = m[:-1] + bytes([m[-1] | 0x80])
    A = [[0] * 5 for _ in range(5)]
    for p in range(0, len(m), 136):
        for i in range(17):
            A[i % 5][i // 5] ^= int.from_bytes(m[p+8*i:p+8*i+8], "little")
        lfsr = 1
        for _ in range(24):
            C = [A[x][0] ^ A[x][1] ^ A[x][2] ^ A[x][3] ^ A[x][4]
                 for x in range(5)]
            D = [C[x - 1] ^ rot(C[(x + 1) % 5], 1) for x in range(5)]
            A = [[A[x][y] ^ D[x] for y in range(5)] for x in range(5)]
            x, y, v = 1, 0, A[1][0]
            for t in range(24):
                x, y = y, (2 * x + 3 * y) % 5
                v, A[x][y] = A[x][y], rot(v, (t + 1) * (t + 2) // 2 % 64)
            A = [[A[x][y] ^ (~A[(x+1) % 5][y] & A[(x+2) % 5][y])
                  for y in range(5)] for x in range(5)]
            for j in range(7):
                if lfsr & 1:
                    A[0][0] ^= 1 << (2**j - 1)
                lfsr = (lfsr << 1) ^ (0x171 if lfsr & 0x80 else 0)
    return b"".join(A[i][0].to_bytes(8, "little") for i in range(4))


# --- Address formats ---
def _polymod(v):
    c = 1
    for x in v:
        b, c = c >> 25, (c & 0x1FFFFFF) << 5 ^ x
        for i, g in enumerate((0x3B6A57B2, 0x26508E6D, 0x1EA119FA,
                               0x3D4233DD, 0x2A1462B3)):
            c ^= g if b >> i & 1 else 0
    return c


def _hrp(h):
    return [ord(c) >> 5 for c in h] + [0] + [ord(c) & 31 for c in h]


def bech32(h20, net="tb"):
    # SegWit version 0 address from a 20-byte hash
    n = int.from_bytes(h20, "big")
    d = [0] + [n >> i & 31 for i in range(155, -1, -5)]
    c = _polymod(_hrp(net) + d + [0] * 6) ^ 1
    d += [c >> i & 31 for i in range(25, -1, -5)]
    return net + "1" + "".join(B32[x] for x in d)


def bech32_ok(t):
    h, _, d = t.lower().rpartition("1")
    if not h or any(c not in B32 for c in d):
        return False
    return _polymod(_hrp(h) + [B32.index(c) for c in d]) == 1


def b58(b):
    b += sha2(b)[:4]
    n, s = int.from_bytes(b, "big"), ""
    while n:
        n, r = divmod(n, 58)
        s = B58[r] + s
    return "1" * (len(b) - len(b.lstrip(b"\0"))) + s


def b58_read(s):
    # Returns the bytes, or None if the checksum fails
    n = 0
    for c in s:
        if c not in B58:
            return None
        n = n * 58 + B58.index(c)
    b = bytes(len(s) - len(s.lstrip("1")))
    b += n.to_bytes((n.bit_length() + 7) // 8, "big")
    return b[:-4] if len(b) > 4 and sha2(b[:-4])[:4] == b[-4:] else None


def eip55(h20):
    t = h20.hex()
    k = keccak(t.encode()).hex()
    return "0x" + "".join(c.upper() if int(d, 16) > 7 else c
                          for c, d in zip(t, k))


def tron(h20):
    return b58(b"\x41" + h20)


# --- Seed phrase (BIP 39) and derivation (BIP 32) ---
def phrase_ok(words):
    if len(words) not in (12, 15, 18, 21, 24):
        return False
    if any(p not in WORDS for p in words):
        return False
    n = 0
    for p in words:
        n = n << 11 | WORDS.index(p)
    c = len(words) // 3
    ins = (n >> c).to_bytes(4 * c, "big")
    return sha(ins)[0] >> (8 - c) == n & (2**c - 1)


def master(words, passphrase=""):
    s = hashlib.pbkdf2_hmac("sha512", " ".join(words).encode(),
                            ("mnemonic" + passphrase).encode(), 2048)
    i = hmac.new(b"Bitcoin seed", s, "sha512").digest()
    return int.from_bytes(i[:32], "big"), i[32:]


def child(k, c, i):
    d = b"\0" + k.to_bytes(32, "big") if i >= 2**31 else compress(mul(k))
    h = hmac.new(c, d + i.to_bytes(4, "big"), "sha512").digest()
    return (int.from_bytes(h[:32], "big") + k) % N, h[32:]


def derive(node, path):
    for p in path.split("/"):
        i = int(p.rstrip("'")) + (2**31 if p.endswith("'") else 0)
        node = child(*node, i)
    return node


def child_pub(q, c, i):
    # Derives from the public key alone: it can look, not spend
    h = hmac.new(c, compress(q) + i.to_bytes(4, "big"), "sha512").digest()
    return add(mul(int.from_bytes(h[:32], "big")), q), h[32:]


def vpub(node, parent, i):
    # Extended public key of a BIP 84 account on the test network
    fingerprint = ripemd160(sha(compress(mul(parent[0]))))[:4]
    return b58(bytes.fromhex("045f1cf6") + b"\x03" + fingerprint
               + i.to_bytes(4, "big") + node[1] + compress(mul(node[0])))


def read_pub(t):
    b = b58_read(t)
    return expand(b[45:]), b[13:45]


def btc_addr(q, net="tb"):
    return bech32(ripemd160(sha(compress(q))), net)


def eth_addr(q):
    b = q[0].to_bytes(32, "big") + q[1].to_bytes(32, "big")
    return eip55(keccak(b)[12:])


if __name__ == "__main__":
    # Check against the official BIP 84 examples
    m = master(["abandon"] * 11 + ["about"])
    for r, d in (("0/0", "bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu"),
                 ("0/1", "bc1qnjg0jd8228aq7egyzacy8cys3knf9xvrerkf9g"),
                 ("1/0", "bc1q8c6fshw2dlwun7ekn9qwf37cu2rn755upcp6el")):
        q = mul(derive(m, "84'/0'/0'/" + r)[0])
        print(r, d, btc_addr(q, "bc") == d)

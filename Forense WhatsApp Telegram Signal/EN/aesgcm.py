# AES-256-GCM in pure Python, osname there is nothing to install. Slow and
# for teaching: in a real case use a maintained library.
import hmac


def _xt(a):
    return (a << 1 ^ 0x11B) & 0xFF if a & 128 else a << 1


def _sbox():
    s, p, q = [0x63] * 256, 1, 1
    while True:
        p ^= _xt(p)
        q ^= q << 1
        q ^= q << 2
        q ^= q << 4
        q &= 255
        if q & 128:
            q ^= 9
        r = q
        for n in range(1, 5):
            r ^= (q << n | q >> 8 - n) & 255
        s[p] = r ^ 0x63
        if p == 1:
            return s


S = _sbox()


def _keys(k):
    w, rc = [list(k[i:i + 4]) for i in range(0, 32, 4)], 1
    for i in range(8, 60):
        t = w[-1][:]
        if i % 8 == 0:
            t = [S[b] for b in t[1:] + t[:1]]
            t[0] ^= rc
            rc = _xt(rc)
        elif i % 8 == 4:
            t = [S[b] for b in t]
        w.append([a ^ b for a, b in zip(w[i - 8], t)])
    return [sum(w[i:i + 4], []) for i in range(0, 60, 4)]


def _block(rk, b):
    s = [a ^ k for a, k in zip(b, rk[0])]
    for r in range(1, 15):
        s = [S[s[(i + 4 * (i % 4)) % 16]] for i in range(16)]
        if r < 14:
            m = []
            for c in range(0, 16, 4):
                a = s[c:c + 4]
                x = a[0] ^ a[1] ^ a[2] ^ a[3]
                m += [a[i] ^ x ^ _xt(a[i] ^ a[(i + 1) % 4])
                      for i in range(4)]
            s = m
        s = [a ^ k for a, k in zip(s, rk[r])]
    return bytes(s)


def _ghash(h, d):
    y = 0
    for i in range(0, len(d), 16):
        y ^= int.from_bytes(d[i:i + 16].ljust(16, b"\0"), "big")
        z, v = 0, h
        for j in range(127, -1, -1):
            if y >> j & 1:
                z ^= v
            v = v >> 1 ^ (0xE1 << 120 if v & 1 else 0)
        y = z
    return y


def _gcm(k, iv, d, encrypting):
    rk = _keys(k)
    h = int.from_bytes(_block(rk, bytes(16)), "big")

    def length(x):
        return (len(x) * 8).to_bytes(16, "big")

    def padded(x):
        return x + bytes(-len(x) % 16)

    j0 = _ghash(h, padded(iv) + length(iv)).to_bytes(16, "big")
    n, out = int.from_bytes(j0[12:], "big"), bytearray()
    for i in range(0, len(d), 16):
        n = n + 1 & 0xFFFFFFFF
        f = _block(rk, j0[:12] + n.to_bytes(4, "big"))
        out += bytes(a ^ b for a, b in zip(d[i:i + 16], f))
    c = bytes(out) if encrypting else d
    g = _ghash(h, padded(c) + length(c)).to_bytes(16, "big")
    return bytes(out), bytes(a ^ b for a, b in zip(g, _block(rk, j0)))


def encrypt(k, iv, d):
    return _gcm(k, iv, d, True)


def decrypt(k, iv, d, tag):
    plain, e = _gcm(k, iv, d, False)
    if not hmac.compare_digest(e, tag):
        raise ValueError("Wrong key or altered file")
    return plain

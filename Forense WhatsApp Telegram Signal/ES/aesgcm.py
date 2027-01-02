# AES-256-GCM en Python puro, para no instalar nada. Lento y didáctico:
# en un caso real usa una biblioteca mantenida.
import hmac


def _xt(a):
    return (a << 1 ^ 0x11B) & 0xFF if a & 128 else a << 1


def _caja():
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


S = _caja()


def _claves(k):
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


def _bloque(rk, b):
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


def _gcm(k, iv, d, cifrar):
    rk = _claves(k)
    h = int.from_bytes(_bloque(rk, bytes(16)), "big")

    def largo(x):
        return (len(x) * 8).to_bytes(16, "big")

    def relleno(x):
        return x + bytes(-len(x) % 16)

    j0 = _ghash(h, relleno(iv) + largo(iv)).to_bytes(16, "big")
    n, sal = int.from_bytes(j0[12:], "big"), bytearray()
    for i in range(0, len(d), 16):
        n = n + 1 & 0xFFFFFFFF
        f = _bloque(rk, j0[:12] + n.to_bytes(4, "big"))
        sal += bytes(a ^ b for a, b in zip(d[i:i + 16], f))
    c = bytes(sal) if cifrar else d
    g = _ghash(h, relleno(c) + largo(c)).to_bytes(16, "big")
    return bytes(sal), bytes(a ^ b for a, b in zip(g, _bloque(rk, j0)))


def cifra(k, iv, d):
    return _gcm(k, iv, d, True)


def descifra(k, iv, d, etiqueta):
    claro, e = _gcm(k, iv, d, False)
    if not hmac.compare_digest(e, etiqueta):
        raise ValueError("Clave incorrecta o archivo alterado")
    return claro

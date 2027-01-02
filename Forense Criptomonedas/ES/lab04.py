import re
from claves import *
from comun import *

PAT = {"bech32": r"\b(?:bc|tb)1[a-z0-9]{39,59}\b",
       "xpub": r"\b[xyzuv]pub[1-9A-HJ-NP-Za-km-z]{100,110}\b",
       "ethereum": r"\b0x[0-9a-fA-F]{40}\b",
       "tron": r"\bT[1-9A-HJ-NP-Za-km-z]{33}\b"}


def valida(tipo, t):
    if tipo == "bech32":
        return bech32_ok(t)
    if tipo == "ethereum":
        return eip55(bytes.fromhex(t[2:])) == t
    return b58_lee(t) is not None


for a in sorted(ruta("equipo").iterdir()):
    txt = a.read_text("utf-8", errors="replace")
    vistos = []
    for tipo, p in PAT.items():
        for t in dict.fromkeys(re.findall(p, txt)):
            vistos.append((tipo, corta(t), valida(tipo, t)))
    # Secuencias de doce palabras seguidas de la lista BIP 39
    for linea in txt.splitlines():
        pal = re.findall(r"[a-z]+", linea)
        for i in range(len(pal) - 11):
            doce = pal[i:i+12]
            if all(p in PALABRAS for p in doce):
                vistos.append(("frase",
                               f"{doce[0]} … {doce[-1]}", frase_ok(doce)))
    for tipo, t, ok in vistos:
        print(f"{a.name:<19} {tipo:<9} {t:<21}",
              "válida" if ok
              else "suma incorrecta")

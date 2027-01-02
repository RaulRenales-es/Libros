import re
from keys import *
from common import *

PAT = {"bech32": r"\b(?:bc|tb)1[a-z0-9]{39,59}\b",
       "xpub": r"\b[xyzuv]pub[1-9A-HJ-NP-Za-km-z]{100,110}\b",
       "ethereum": r"\b0x[0-9a-fA-F]{40}\b",
       "tron": r"\bT[1-9A-HJ-NP-Za-km-z]{33}\b"}


def valid(kind, t):
    if kind == "bech32":
        return bech32_ok(t)
    if kind == "ethereum":
        return eip55(bytes.fromhex(t[2:])) == t
    return b58_read(t) is not None


for a in sorted(path("laptop").iterdir()):
    txt = a.read_text("utf-8", errors="replace")
    found = []
    for kind, p in PAT.items():
        for t in dict.fromkeys(re.findall(p, txt)):
            found.append((kind, short(t), valid(kind, t)))
    # Runs of twelve consecutive words from the BIP 39 list
    for line in txt.splitlines():
        words = re.findall(r"[a-z]+", line)
        for i in range(len(words) - 11):
            twelve = words[i:i+12]
            if all(p in WORDS for p in twelve):
                found.append(("phrase",
                               f"{twelve[0]} … {twelve[-1]}", phrase_ok(twelve)))
    for kind, t, ok in found:
        print(f"{a.name:<19} {kind:<9} {t:<21}",
              "valid" if ok
              else "bad checksum")

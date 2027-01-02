from collections import Counter
from comun import *

TX, NOM = txs_btc(), nombres()
robo = next(x for x in TX if len(x["vin"]) == 3 and len(x["vout"]) == 1)
ladron = dir_sal(robo["vout"][0])
IRENE = next(d for d, n in NOM.items() if n.startswith("Irene"))


def es_mezcla(x):
    # Tres o más salidas idénticas y tres o más dueños posibles
    veces = Counter(s["value"] for s in x["vout"]).most_common(1)[0][1]
    return veces >= 3 and len({dir_ent(e) for e in x["vin"]}) >= 3


def grupos(excluir):
    jefe = {}

    def busca(a):
        while jefe.setdefault(a, a) != a:
            a = jefe[a]
        return a

    for x in TX:
        if excluir and es_mezcla(x):
            continue
        ent = [dir_ent(e) for e in x["vin"]]
        sal = [dir_sal(s) for s in x["vout"] if dir_sal(s)]
        # Si una de dos salidas es de un tercero conocido, la otra es cambio
        if ent and len(sal) == 2 and sum(d in NOM for d in sal) == 1:
            ent.append(next(d for d in sal if d not in NOM))
        for d in ent[1:]:
            jefe[busca(d)] = busca(ent[0])
    for x in TX:
        for s in x["vout"]:
            if dir_sal(s):
                busca(dir_sal(s))
    res = {}
    for d in jefe:
        res.setdefault(busca(d), set()).add(d)
    return [g for g in res.values() if len(g) > 1]


for ex in (False, True):
    g = grupos(ex)
    print("Mezclas excluidas:",
          "sí" if ex else "no", "·",
          "grupos:", sorted(map(len, g), reverse=True))
    print("  ¿Irene y el ladrón juntos?",
          "sí" if any({IRENE, ladron} <= x for x in g) else "no")

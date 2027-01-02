from comun import *
from firma import comprueba, etiquetas, spf, zona

Z = zona()


def politica(dom):
    # Sube por el árbol del DNS hasta encontrar registros DMARC
    p, hallados = dom.split("."), []
    for i in range(len(p)):
        n = ".".join(p[i:])
        r = etiquetas(Z.get("_dmarc." + n, ""))
        if r:
            hallados.append((n, r))
    return hallados[-1] if hallados else (dom, {})


for nombre, m in correos():
    visible = dominio(direccion(m, "From"))
    org, reg = politica(visible)
    sobre = dominio(str(m["Return-Path"]).strip("<> "))
    a_spf = (spf(sobre, entrada(m)[1]) == "pass"
             and politica(sobre)[0] == org)
    a_dkim = any(v and politica(d)[0] == org
                 for d, _, v in comprueba(crudo(nombre)))
    res = ("pass" if a_spf or a_dkim else "fail") if reg else "none"
    dice = re.search(r"dmarc=(\w+)", str(m["Authentication-Results"]))[1]
    assert res == dice
    print(nombre, f"{visible:<24}", "SPF", "+" if a_spf else "-", "DKIM",
          "+" if a_dkim else "-", f"dmarc={res}", f"p={reg.get('p', '·')}")

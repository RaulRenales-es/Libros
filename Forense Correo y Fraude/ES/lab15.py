import xml.etree.ElementTree as ET
from comun import *

B = "banco"
NS = {"p": "urn:iso:std:iso:20022:tech:xsd:pain.001.001.09"}
maestro = {m["iban"] for m in lee_csv(B, "maestro.csv")}
r = ET.parse(ruta(B, "lote.xml")).getroot()
suma = 0
for t in r.iterfind(".//p:CdtTrfTxInf", NS):
    nom, cta, imp, ref = (t.findtext(x, namespaces=NS) for x in (
        "p:Cdtr/p:Nm", "p:CdtrAcct/p:Id/p:IBAN", "p:Amt/p:InstdAmt",
        "p:PmtId/p:EndToEndId"))
    suma += centimos(imp)
    print(f"{ref:<13} {euros(centimos(imp)):>11}  {nom:<28}",
          "" if cta in maestro else
          "← cuenta nueva")
total = r.findtext(".//p:CtrlSum", namespaces=NS)
print("suma de control:", euros(suma),
      suma == centimos(total))
v = lee_json(B, "verificacion.json")
lote = v["lotes"]
print("lotes verificados:",
      lote["verificar"], "·",
      "desde", lote["desde"], "·",
      lote["solicita"])
for c in v["consultas"]:
    print(hora(c["hora"]), c["resultado"],
          c["nombre"], "→", c["decision"])

import xml.etree.ElementTree as ET
from common import *

B = "bank"
NS = {"p": "urn:iso:std:iso:20022:tech:xsd:pain.001.001.09"}
master = {m["iban"] for m in read_csv(B, "master.csv")}
r = ET.parse(path(B, "batch.xml")).getroot()
total_sum = 0
for t in r.iterfind(".//p:CdtTrfTxInf", NS):
    nm, acct, amt, ref = (t.findtext(x, namespaces=NS) for x in (
        "p:Cdtr/p:Nm", "p:CdtrAcct/p:Id/p:IBAN", "p:Amt/p:InstdAmt",
        "p:PmtId/p:EndToEndId"))
    total_sum += cents(amt)
    print(f"{ref:<13} {euros(cents(amt)):>11}  {nm:<28}",
          "" if acct in master else
          "← new account")
total = r.findtext(".//p:CtrlSum", namespaces=NS)
print("control sum:", euros(total_sum),
      total_sum == cents(total))
v = read_json(B, "verification.json")
batch = v["batches"]
print("batches verified:",
      batch["verify"], "·",
      "since", batch["since"], "·",
      batch["requested_by"])
for c in v["queries"]:
    print(stamp(c["time"]), c["result"],
          c["name"], "→", c["decision"])

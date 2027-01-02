from common import *
from mailsig import spf

for name, m in mails():
    _, ip, _ = entry(m)
    envelope = domain_of(str(m["Return-Path"]).strip("<> "))
    print(name, f"{ip:<15}", f"{spf(envelope, ip):<5}", envelope)
print("if we ask about the visible domain of m08:",
      spf("valdecierzo.example", "198.51.100.140"))

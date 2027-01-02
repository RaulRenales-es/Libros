from common import *

for name, m in mails():
    frm = address(m, "From")
    odd = []
    for field in ("Return-Path", "Reply-To", "Message-ID"):
        d = domain_of(str(m.get(field, "")).strip("<> "))
        if d and d != domain_of(frm):
            odd.append(f"{field}: {d}")
    print(name, frm)
    print("   ", m["Subject"])
    for a in odd:
        print("    ≠", a)

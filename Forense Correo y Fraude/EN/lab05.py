from common import *
from mailsig import check

for name, _ in mails():
    for dom, body, good in check(raw(name)):
        print(name, f"{dom:<24}", "body",
              "intact " if body
              else "changed",
              "signature", "OK" if good else "BAD")
# A single character changed in the account
forged = raw("m09").replace(b"618", b"619", 1)
print("m09 altered:", check(forged)[0][1:])

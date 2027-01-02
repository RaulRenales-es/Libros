from common import *
from mailsig import check


def look(text, b):
    d, body, good = next(x for x in check(b)
                           if x[0] == "orbaneja.example")
    print(f"{text:<34}", "body", body, "·",
          "signature", good)


b = raw("m05")
look("as received", b)
cut = b.rindex(b"--\r\n")
print("  added by the list:",
      b[cut:].decode().split("\r\n")[1])
b = b[:cut]
look("without the list footer", b)
b = b.replace(b"Subject: [Asofundi] ", b"Subject: ")
look("and with the original subject", b)

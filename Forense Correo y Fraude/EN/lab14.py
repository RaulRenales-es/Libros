from common import *


def valid(i):
    i = i.replace(" ", "")
    n = "".join(str(int(c, 36)) for c in i[4:] + i[:4])
    return int(n) % 97 == 1


known = {m["iban"]: m["supplier"]
          for m in read_csv("bank",
                           "master.csv")}
PAT = r"\b[A-Z]{2}\d{2}(?: ?\d{4}){4,5}\b"
for name, m in mails():
    t = m.get_body(("plain",)).get_content()
    for a in m.iter_attachments():
        t += a.get_content().decode("latin-1")
    for i in dict.fromkeys(re.findall(PAT, t)):
        j = i.replace(" ", "")
        print(name, i, j[:2], "check",
              "OK" if valid(j) else "BAD", "·",
              known.get(j, "not in the master file"))
bad = "ES" + str(int(j[2:4]) % 97 + 1) + j[4:]
print("with one digit changed:", valid(bad))

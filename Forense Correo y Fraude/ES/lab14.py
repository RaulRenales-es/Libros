from comun import *


def valido(i):
    i = i.replace(" ", "")
    n = "".join(str(int(c, 36)) for c in i[4:] + i[:4])
    return int(n) % 97 == 1


buenas = {m["iban"]: m["proveedor"]
          for m in lee_csv("banco",
                           "maestro.csv")}
PAT = r"\b[A-Z]{2}\d{2}(?: ?\d{4}){4,5}\b"
for nombre, m in correos():
    t = m.get_body(("plain",)).get_content()
    for a in m.iter_attachments():
        t += a.get_content().decode("latin-1")
    for i in dict.fromkeys(re.findall(PAT, t)):
        j = i.replace(" ", "")
        print(nombre, i, j[:2], "control",
              "OK" if valido(j) else "MAL", "·",
              buenas.get(j, "no está en el maestro"))
mal = "ES" + str(int(j[2:4]) % 97 + 1) + j[4:]
print("con un dígito cambiado:", valido(mal))

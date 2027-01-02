from comun import *

for nombre, m in correos():
    de = direccion(m, "From")
    raros = []
    for campo in ("Return-Path", "Reply-To", "Message-ID"):
        d = dominio(str(m.get(campo, "")).strip("<> "))
        if d and d != dominio(de):
            raros.append(f"{campo}: {d}")
    print(nombre, de)
    print("   ", m["Subject"])
    for a in raros:
        print("    ≠", a)

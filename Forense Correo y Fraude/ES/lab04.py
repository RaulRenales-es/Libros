from comun import *
from firma import spf

for nombre, m in correos():
    _, ip, _ = entrada(m)
    sobre = dominio(str(m["Return-Path"]).strip("<> "))
    print(nombre, f"{ip:<15}", f"{spf(sobre, ip):<5}", sobre)
print("si preguntamos por el dominio visible de m08:",
      spf("valdecierzo.example", "198.51.100.140"))

from comun import *
from firma import comprueba

for nombre, _ in correos():
    for dom, cuerpo, vale in comprueba(crudo(nombre)):
        print(nombre, f"{dom:<24}", "cuerpo",
              "intacto  " if cuerpo
              else "cambiado ",
              "firma", "OK" if vale else "NO")
# Un solo carácter cambiado en la cuenta
falso = crudo("m09").replace(b"618", b"619", 1)
print("m09 alterado:", comprueba(falso)[0][1:])

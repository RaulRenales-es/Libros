from comun import *

m = Memoria()


def camina(paso):
    va, sal, tope = m.q(m.lista + paso), [], 0
    while va != m.lista and tope < 200:
        p = m.proceso(va - 40)
        if not p:
            print("  enlace roto hacia", hex(va - 40))
            break
        sal.append(p)
        va, tope = m.q(va + paso), tope + 1
    return sal


print("Hacia delante")
a = camina(0)
for p in a:
    print(f"  {p['pid']:5} {p['ppid']:5} {hms(p['crea'])} {p['nombre']}")
print("Hacia atrás")
b = camina(8)
va_a = {p["pid"] for p in a}
print("  solo hacia atrás:",
      [f"{p['pid']} {p['nombre']}" for p in b if p["pid"] not in va_a])

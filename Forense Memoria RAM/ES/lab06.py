from comun import *

m = Memoria()
lista = set()
for paso in (0, 8):                           # unión de ambos sentidos
    va = m.q(m.lista + paso)
    while va != m.lista and m.proceso(va - 40):
        lista.add(va - 40)
        va = m.q(va + paso)
tabla = set()
va = m.pids
while m.q(va):
    tabla.add(m.q(va + 8))
    va += 16
hilos = {h["prop"] for h in m.hilos() if not h["fin"]}
red = {c["prop"] for c in m.conexiones()}
print("  pid nombre          lista tabla hilos red  fin")
for p in m.procesos():
    v = p["va"]
    s = ["x" if v in c else "." for c in (lista, tabla, hilos, red)]
    print(f"{p['pid']:5} {p['nombre']:15} {s[0]:5} {s[1]:5} {s[2]:5} "
          f"{s[3]:4} {hms(p['fin'])}")

from comun import *

m = Memoria()
lista = m.controladores()
todos = m.controladores(oculto=True)
print("En la lista:", [n for _, _, n, _ in lista])
for base, tam, n, a in todos:
    if a not in {x[3] for x in lista}:
        print("Solo por barrido:", n, hex(base), tam, "bytes",
              m.lee(base, 2))
i = 0
while (d := m.q(m.avisos + 8 * i)):
    for nombre, v in (("lista", lista), ("barrido", todos)):
        mod = [n for b, t, n, _ in v if b <= d < b + t]
        print("aviso", i, hex(d), nombre,
              mod[0] if mod else "SIN MÓDULO")
    i += 1

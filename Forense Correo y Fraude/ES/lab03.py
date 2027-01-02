from comun import *

for nombre, m in correos():
    if nombre not in ("m02", "m05", "m08"):
        continue
    print(nombre, "· Date:", hora(m["Date"].datetime))
    antes = None
    # Se lee de abajo arriba: el primer salto es el último de la lista
    for por, ip, d in reversed(saltos(m)):
        seg = (d - (antes or d)).total_seconds()
        propio = "nuestro" if por == NUESTRO else \
            "ajeno"
        print(f"   {hora(d)} {ip:<14} {seg:>+6.0f} s  {por} · {propio}")
        antes = d

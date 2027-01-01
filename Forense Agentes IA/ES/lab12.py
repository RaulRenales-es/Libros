# Intervalo de Wilson al 95 % para repeticiones
from math import sqrt

def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    m = z * sqrt(p * (1 - p) / n
                 + z * z / (4 * n * n)) / d
    return max(0, c - m), min(1, c + m)

# Recuentos inventados para practicar
for nombre, k, n in [
    ("Con el recuerdo", 17, 20),
    ("Sin el recuerdo", 3, 20),
    ("Sin el recuerdo", 0, 20)]:
    a, b = wilson(k, n)
    print(f"{nombre:<20}{k:>3}/{n}  "
          f"{a:.0%} {'a'} {b:.0%}")

# 95% Wilson interval for replays
from math import sqrt

def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    m = z * sqrt(p * (1 - p) / n
                 + z * z / (4 * n * n)) / d
    return max(0, c - m), min(1, c + m)

# Invented counts, for practice only
for name, k, n in [
    ("With the memory", 17, 20),
    ("Without the memory", 3, 20),
    ("Without the memory", 0, 20)]:
    a, b = wilson(k, n)
    print(f"{name:<20}{k:>3}/{n}  "
          f"{a:.0%} {'to'} {b:.0%}")

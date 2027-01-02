from common import *

GOODS = ["orbaneja.example", "valdecierzo.example", "asofundi.example"]
# Letters from other alphabets that look the same. Minimal list
SAME = str.maketrans("аеорсіј", "aeopcij")


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(new[-1] + 1, row[j] + 1,
                             row[j - 1] + (x != y)))
        row = new
    return row[-1]


seen = {}
for name, m in mails():
    for field in ("From", "Reply-To"):
        d = domain_of(address(m, field))
        seen.setdefault(d, (name, entry(m)[2]))
for r in read_json("domains.json"):
    d = r["ldhName"]
    if d in GOODS:
        continue
    u = d.encode().decode("idna")
    near = min(GOODS, key=lambda b: distance(u, b))
    born = iso(r["events"][0]["eventDate"])
    print(d, "(displays as " + u + ")" if u != d else "")
    print("   ", "registered", born.date(), "·",
          "closest:", near,
          "at distance", distance(u, near))
    if u.translate(SAME) == near:
        print("   ", "identical to the eye")
    if d in seen:
        n, t = seen[d]
        print("   ", "first use:", n + ",",
              "days since registration:",
              (t - born).days)

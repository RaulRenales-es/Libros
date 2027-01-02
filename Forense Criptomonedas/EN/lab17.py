from common import *

D = Decimal
pr = read_csv("prices.csv")
items = [("BTC", "stolen", D("1.79680000"), "btc_eur"),
            ("USDT", "stolen", D(51500), "usdt_eur"),
            ("BTC", "seized", D("0.59665250"), "btc_eur"),
            ("USDT", "frozen", D(31500), "usdt_eur")]
print(f"{'':<16}", *(f"{p['reason']:>12}" for p in pr))
print(f"{'':<16}", *(f"{p['date']:>12}" for p in pr))
for a, what, n, col in items:
    print(f"{a + ' ' + what:<16}", *(
        f"{(n * D(p[col])).quantize(D('0.01')):>12}" for p in pr))

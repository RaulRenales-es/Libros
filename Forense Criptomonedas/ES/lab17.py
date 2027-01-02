from comun import *

D = Decimal
pr = lee_csv("precios.csv")
partidas = [("BTC", "sustraídos", D("1.79680000"), "btc_eur"),
            ("USDT", "sustraídos", D(51500), "usdt_eur"),
            ("BTC", "incautados", D("0.59665250"), "btc_eur"),
            ("USDT", "congelados", D(31500), "usdt_eur")]
print(f"{'':<16}", *(f"{p['motivo']:>12}" for p in pr))
print(f"{'':<16}", *(f"{p['fecha']:>12}" for p in pr))
for a, que, n, col in partidas:
    print(f"{a + ' ' + que:<16}", *(
        f"{(n * D(p[col])).quantize(D('0.01')):>12}" for p in pr))

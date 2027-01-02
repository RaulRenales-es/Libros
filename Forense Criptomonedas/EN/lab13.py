from datetime import timedelta
from common import *

x = next(t for t in btc_txs()
         if any("scriptpubkey" in s for s in t["vout"]))
memo = next(s for s in x["vout"] if "scriptpubkey" in s)
memo = bytes.fromhex(memo["scriptpubkey"])[2:].decode()
t0 = datetime.fromtimestamp(x["status"]["block_time"], UTC)
sat = x["vout"][0]["value"]
# Service rate at that time and its fee: data of the case
expected = float(sat / 10**8 * 92180 * 0.993)
print("In", btc(sat), "BTC ·", stamp(t0.isoformat()), "·",
      "expected", f"{expected:.2f} USDT")
rows = read_csv("tron", "transfers.csv")
for hours, tol in ((18, .20), (12, .10), (4, .05), (1, .001)):
    c = [f for f in rows
         if t0 <= iso(f["time"]) <= t0 + timedelta(hours=hours)
         and abs(float(f["usdt"]) / expected - 1) <= tol]
    print(f"  {hours:>2} h ±{tol:.1%}",
          "candidates:", len(c))
dest = memo.split(":")[2]
print("Memo:", memo[:12] + short(dest))
print("Only candidate = memo destination:", c[0]["to"] == dest)

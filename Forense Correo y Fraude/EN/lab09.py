import base64
from datetime import timedelta
from common import *

INI = datetime(1601, 1, 1, tzinfo=UTC)


def thread(t):
    # Thread-Index: creation time, GUID and one mark per reply
    b = base64.b64decode(t)
    base = int.from_bytes(b[1:6], "big") << 24
    times = [base]
    for i in range(22, len(b), 5):
        n = int.from_bytes(b[i:i + 4], "big")
        shift = 23 if n >> 31 else 18
        times.append(base + ((n & 2**31 - 1) << shift))
    return b[6:22].hex()[:8], [INI + timedelta(microseconds=f // 10)
                               for f in times]


for name, m in mails():
    when = m["Date"].datetime
    print(name, stamp(when), "zone", when.strftime("%z"),
          "delivery",
          f"{(entry(m)[2] - when).total_seconds():+.0f} s")
    if m["In-Reply-To"]:
        print("   ", "replies to", m["In-Reply-To"])
    if m["Thread-Index"]:
        g, f = thread(m["Thread-Index"])
        print("   ", "thread", g, "·",
              " → ".join(stamp(x) for x in f))

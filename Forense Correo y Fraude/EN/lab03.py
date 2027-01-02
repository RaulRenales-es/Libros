from common import *

for name, m in mails():
    if name not in ("m02", "m05", "m08"):
        continue
    print(name, "· Date:", stamp(m["Date"].datetime))
    before = None
    # Read from the bottom up: the first hop is the last on the list
    for by, ip, d in reversed(hops(m)):
        secs = (d - (before or d)).total_seconds()
        owner = "ours" if by == OURS else \
            "not ours"
        print(f"   {stamp(d)} {ip:<14} {secs:>+6.0f} s  {by} · {owner}")
        before = d

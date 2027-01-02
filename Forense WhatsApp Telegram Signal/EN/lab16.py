import struct
from common import *

d = (EV / "ivan" / "screenshot.png").read_bytes()
p = 8
while p < len(d):
    n, kind = struct.unpack(">I4s", d[p:p + 8])
    c = d[p + 8:p + 8 + n]
    if kind == b"IHDR":
        print("IHDR", *struct.unpack(">II", c[:8]))
    elif kind == b"tEXt":
        print("tEXt", c.replace(b"\0", b" = ").decode("latin-1"))
    elif kind == b"tIME":
        print("tIME", "{}-{:02}-{:02} {:02}:{:02}:{:02} UTC".format(
            *struct.unpack(">HBBBBB", c)))
    p += 12 + n
v = read_json("ivan", "screenshot_transcript.json")
print("Time in the phone's bar:",
      v["bar_time"])
for b in v["bubbles"]:
    doubts = []
    if b["stamp"] > v["bar_time"]:
        doubts.append("later than the bar")
    if b["side"] == "left" and b["ticks"]:
        doubts.append("received, yet has ticks")
    print(" ", b["stamp"], b["side"], b["text"][:30], "<-" if doubts
          else "", "; ".join(doubts))

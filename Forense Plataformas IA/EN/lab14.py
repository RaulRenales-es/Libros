import re
from common import *


def groups(t, n=5):
    p = re.findall(r"\w+", t.lower())
    return {" ".join(p[i:i + n]) for i in range(len(p) - n + 1)}


chat = next(c for c in gpt_chats() if len(leaves(c)) > 1)
ai = groups(text(chat["mapping"][chat["current_node"]]))
for f in sorted((EV / "bids").glob("*.txt")):
    theirs = groups(f.read_text("utf-8"))
    both = ai & theirs
    print(f.stem, "| shared groups:",
          f"{len(both)}/{len(ai)} ({len(both) / len(ai):.0%})")
    for g in sorted(both)[:3]:
        print("   ·", g)

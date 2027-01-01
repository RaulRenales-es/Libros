# Execution tree of one session
import sys
from common import load

sess = sys.argv[1] if len(sys.argv) > 1 else "S-1058"
sp = [s for s in load("spans.jsonl")
      if s["span"].startswith(sess)]
def draw(parent, level=0):
    for s in sorted((x for x in sp if x["parent"]
                     == parent), key=lambda x: x["start"]):
        c = s["attributes"].get("gen_ai.tool.call.id", "")
        print(s["start"][11:19], "  " * level
              + s["name"], c)
        draw(s["span"], level + 1)
draw(None)

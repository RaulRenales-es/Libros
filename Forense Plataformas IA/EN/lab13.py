from difflib import SequenceMatcher
from common import *

shot = read_json("screenshot",
               "transcript.json")
chat = next(c for c in gpt_chats() if c["title"] == shot["title"])
for leaf in leaves(chat):
    ask, reply = branch(chat, leaf)[-2:]
    current = leaf == chat["current_node"]
    print("Active branch" if current else
          "Abandoned branch")
    for what, node, says in (("prompt", ask, shot["prompt"]),
                            ("answer", reply, shot["answer"])):
        r = SequenceMatcher(None, text(node), says, False).ratio()
        h = stamp(epoch(node["message"]["create_time"]))
        print(f"   {what:<10}{h} ", "similarity",
              f"{r:.2f}")
stamp_parts = shot["file"].rsplit(".", 1)[0].split()[-2:]
local = datetime.strptime(" ".join(stamp_parts), "%Y-%m-%d %H%M%S")
print("File name:", local, "->",
      stamp(local - timedelta(hours=1)), "UTC")

from common import *

chat = next(c for c in gpt_chats() if len(leaves(c)) > 1)
nodes = chat["mapping"]
active = {n["id"] for n in branch(chat)}
print(chat["title"], "|", "nodes:", len(nodes),
      "|", "branches:", len(leaves(chat)))


def draw(i, level):
    n = nodes[i]
    m = n["message"]
    if m and m["weight"]:
        h = stamp(epoch(m["create_time"]))[6:]
        mark = "*" if i in active else " "
        print(f"{mark} {h} {'  ' * level}{m['author']['role'][:4]}: "
              f"{text(n)[:42]}")
        level += 1
    for h in n["children"]:
        draw(h, level)


draw(next(i for i, n in nodes.items() if not n["parent"]), 0)
print("* branch shown by the app")

from keys import *
from common import *

p = read_json("paper", "transcript.json")
words = p["words"]
wanted = p["known_address"]
gap = words.index(None)
valid_words = [w for w in WORDS
           if phrase_ok(words[:gap] + [w] + words[gap+1:])]
print("Missing word: number", gap + 1)
print("Candidates:", len(WORDS))
print("They pass the checksum:",
      len(valid_words))
for w in valid_words:
    m = master(words[:gap] + [w] + words[gap+1:])
    d = btc_addr(mul(derive(m, "84'/1'/0'/0/0")[0]))
    if d == wanted:
        print("It generates the known address:", w)

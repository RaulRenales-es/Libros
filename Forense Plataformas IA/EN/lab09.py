import re
from common import *

known = {c["id"] for c in gpt_chats()}
Q = """SELECT v.id, v.visit_time, u.url, u.title
       FROM visits v JOIN urls u ON u.id = v.url ORDER BY v.id"""
for eq in ("ALM-OF12", "ALM-CO07"):
    print(eq)
    before = None
    for i, us, url, title in sql("browser/"
                               + eq + "_History", Q):
        if before and i - before > 1:
            print("   ···", "missing", i - before - 1,
                  "identifiers")
        before, note = i, ""
        m = re.search(r"chatgpt\.com/(c|share)/([0-9a-f-]+)", url)
        if m and m[1] == "share":
            note = "<- shared link"
        elif m and m[2] not in known:
            note = "<- not in the export"
        elif "utm_source=chatgpt.com" in url:
            note = "<- ChatGPT tag"
        print("  ", i, stamp(webkit(us)), title[:30])
        if note:
            print(" " * 8, note)

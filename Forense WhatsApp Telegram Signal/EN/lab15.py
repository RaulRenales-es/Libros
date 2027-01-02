import re
from common import *

t = (EV / "ivan" / "exported_chat.txt"
     ).read_text("utf-8")
LINE = re.compile(r"\u200e?\[(.+?), (.+?)\] (.+?): (.*)")
txt = []
for l in t.splitlines():
    day, h, who, body = LINE.match(l).groups()
    d = datetime.strptime(day + h, "%d/%m/%y%H:%M:%S")
    txt.append((d.replace(tzinfo=LOCAL).astimezone(UTC), body))


def compare(name, rows):
    print(name)
    make_db = {d.replace(microsecond=0): x for d, x in rows}
    for d, body in txt:
        if d not in make_db:
            print("   +", stamp(d), body)
        elif make_db[d] and make_db[d] != body:
            print("   ≠", stamp(d), "does not match")
            print("    ", "exported:", body)
            print("    ", "database:", make_db[d])


compare("Export against Iván's copy",
        [(apple(d), x) for d, x in sql(
            IVAN, "SELECT ZMESSAGEDATE, ZTEXT FROM ZWAMESSAGE")])
compare("Export against Nuria's phone",
        [(ms(d), x) for d, x in sql_wal(
            NURIA, "SELECT timestamp, text_data FROM message")])

from textwrap import fill
from common import *

BD = "phone/" + "deepseek_chat_7310.db"
PRE = "chat_session_messages_"
listed = {i: t for i, t in sql(BD, "SELECT id, title "
                              "FROM chat_session_list")}
tables = [x[0] for x in sql(BD, "SELECT name FROM sqlite_master "
                            f"WHERE name LIKE '{PRE}%'")]
for tab in tables:
    ident = tab[len(PRE):]
    print(ident, "|", listed.get(ident, "ORPHAN: not in the list"))
    for role, frag, s in sql(BD, "SELECT role, fragments, inserted_at "
                            f"FROM {tab} ORDER BY inserted_at"):
        print("  ", stamp(epoch(s)), role)
        print(fill(json.loads(frag)[0]["content"], 70,
                   initial_indent=" " * 6, subsequent_indent=" " * 6))

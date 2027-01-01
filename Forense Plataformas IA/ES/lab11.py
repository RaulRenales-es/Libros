from textwrap import fill
from comun import *

BD = "movil/" + "deepseek_chat_7310.db"
PRE = "chat_session_messages_"
lista = {i: t for i, t in sql(BD, "SELECT id, title "
                              "FROM chat_session_list")}
tablas = [x[0] for x in sql(BD, "SELECT name FROM sqlite_master "
                            f"WHERE name LIKE '{PRE}%'")]
for tab in tablas:
    ident = tab[len(PRE):]
    print(ident, "|", lista.get(ident, "HUÉRFANA: no está en la lista"))
    for rol, frag, s in sql(BD, "SELECT role, fragments, inserted_at "
                            f"FROM {tab} ORDER BY inserted_at"):
        print("  ", hora(epoch(s)), rol)
        print(fill(json.loads(frag)[0]["content"], 70,
                   initial_indent=" " * 6, subsequent_indent=" " * 6))

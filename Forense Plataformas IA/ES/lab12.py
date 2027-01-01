from comun import *

ses = lee_csv("proveedor", "sesiones.csv")
for s in sorted({x["session"] for x in ses}):
    v = [x for x in ses if x["session"] == s]
    print(s, v[0]["ip"], v[0]["client"])
    print("  ", hora(iso(v[0]["time_utc"])), "->",
          hora(iso(v[-1]["time_utc"])))
    print("  ", ", ".join(x["event"] for x in v))
print()
aud = lee_csv("claude", "auditoria.csv")
comunes = {x["ip"] for x in ses} & {x["ip_address"] for x in aud}
for ip in sorted(comunes):
    gente = {x["actor_info"].split("@")[0] for x in aud
             if x["ip_address"] == ip}
    print(ip, "también en Claude:",
          ", ".join(sorted(gente)))

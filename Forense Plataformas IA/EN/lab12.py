from common import *

ses = read_csv("provider", "sessions.csv")
for s in sorted({x["session"] for x in ses}):
    v = [x for x in ses if x["session"] == s]
    print(s, v[0]["ip"], v[0]["client"])
    print("  ", stamp(iso(v[0]["time_utc"])), "->",
          stamp(iso(v[-1]["time_utc"])))
    print("  ", ", ".join(x["event"] for x in v))
print()
aud = read_csv("claude", "audit.csv")
common_ips = {x["ip"] for x in ses} & {x["ip_address"] for x in aud}
for ip in sorted(common_ips):
    people = {x["actor_info"].split("@")[0] for x in aud
             if x["ip_address"] == ip}
    print(ip, "also in Claude:",
          ", ".join(sorted(people)))

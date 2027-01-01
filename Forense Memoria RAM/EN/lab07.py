from common import *

m = Memory()
ps = m.processes()
by = {p["pid"]: p for p in ps}
PARENT = {"svchost.exe": "services.exe", "services.exe": "sessmgr.exe"}


def draw(pid, level):
    for p in (x for x in ps if x["ppid"] == pid and x["pid"] != pid):
        end = " (ended)" if p["end"] else ""
        print(f"{'  ' * level}{p['pid']} {p['name']}",
              hms(p["create"]) + end)
        draw(p["pid"], level + 1)


draw(0, 0)
print()
for p in ps:
    parent = by.get(p["ppid"], {}).get("name")
    if PARENT.get(p["name"], parent) != parent:
        print(p["pid"], "unexpected parent:", parent)
    if not p["dtb"]:
        continue
    img = m.q(p["peb"], 1, p["dtb"])
    z = next(z for z in m.regions(p) if z["start"] == img)
    claims = m.modules(p)[0][2]
    actual, deleted = m.file_obj(z["fref"])
    if claims != actual or deleted:
        print(p["pid"], "claims:    ", claims)
        print(p["pid"], "comes from:", actual,
              "(delete pending)" if deleted else "")
    if p["name"] in ("winword.exe", "svchost.exe"):
        print(p["pid"], m.cmdline(p))

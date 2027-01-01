from comun import *

IA = ("chatgpt.com", "claude.ai", "gemini.google.com", "copilot")
for f in sorted((EV / "navegador"
                 / "extensiones").glob("*/manifest.json")):
    m = json.loads(f.read_text("utf-8"))
    sitios = m["host_permissions"]
    todo = "<all_urls>" in sitios
    lee = [s for s in sitios if any(d in s for d in IA)]
    print(f"{f.parent.name[:8]}… {m['name']} {m['version']}")
    print("  ", "puede leer chats de IA:",
          "sí, todos los sitios" if todo
          else ", ".join(s.split("/")[2] for s in lee) or "no")
    if (todo or lee) and "cookies" in m["permissions"]:
        print("  ", "ATENCIÓN: también cookies, o sea, sesiones")

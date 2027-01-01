from common import *

IA = ("chatgpt.com", "claude.ai", "gemini.google.com", "copilot")
for f in sorted((EV / "browser"
                 / "extensions").glob("*/manifest.json")):
    m = json.loads(f.read_text("utf-8"))
    sites = m["host_permissions"]
    everything = "<all_urls>" in sites
    reads = [s for s in sites if any(d in s for d in IA)]
    print(f"{f.parent.name[:8]}… {m['name']} {m['version']}")
    print("  ", "can read AI chats:",
          "yes, every site" if everything
          else ", ".join(s.split("/")[2] for s in reads) or "no")
    if (everything or reads) and "cookies" in m["permissions"]:
        print("  ", "WARNING: cookies too, that is, sessions")

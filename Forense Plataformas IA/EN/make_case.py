# Builds the Celosía file. WARNING: contains the solution.
# People, companies, accounts and identifiers are all invented.
import csv, json, random, shutil, sqlite3, struct, zlib
from datetime import datetime, timezone
from common import EV

R = random.Random(20261118)
LUCIA = "lucia.ferrer@correo.example"
LWORK = "lferrer@almenara.example"
AND = "avidal@almenara.example"
OFFICE, HOME, OTHER = "198.51.100.24", "192.0.2.77", "203.0.113.58"


def uid():
    h = f"{R.getrandbits(128):032x}"
    return "-".join((h[:8], h[8:12], h[12:16], h[16:20], h[20:]))


def t(day, hms):
    h, m, s = map(int, hms.split(":"))
    return datetime(2026, 11, day, h, m, s, tzinfo=timezone.utc)


def z(day, hms):
    return t(day, hms).strftime("%Y-%m-%dT%H:%M:%SZ")


def save(path, data):
    f = EV / path
    f.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, bytes):
        f.write_bytes(data)
    elif isinstance(data, str):
        f.write_bytes(data.encode("utf-8"))
    else:
        s = json.dumps(data, ensure_ascii=False, indent=1)
        f.write_bytes(s.encode("utf-8"))


def table(path, fields, rows):
    f = EV / path
    f.parent.mkdir(parents=True, exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="") as g:
        w = csv.writer(g, lineterminator="\n")
        w.writerow(fields)
        w.writerows(rows)


# --- ChatGPT: each conversation is a tree of nodes ---
class Chat:
    def __init__(self, title, day, hms):
        self.root = uid()
        self.m = {self.root: dict(id=self.root, parent=None,
                                  children=[], message=None)}
        self.d = dict(id=uid(), title=title,
                      create_time=t(day, hms).timestamp())
        self.last = self.root

    def put(self, role, txt, day=None, hms=None, parent=None, weight=1.0,
            kind="text", att=None):
        n, parent = uid(), parent or self.last
        body = {"content_type": kind}
        if kind == "user_editable_context":
            body["user_profile"] = txt
        else:
            body["parts"] = [txt]
        meta = {}
        if att:
            meta["attachments"] = [dict(id="file-" + uid()[:8], **att)]
        if role == "assistant":
            meta["model_slug"] = "gpt-x"
        at = t(day, hms).timestamp() if day else None
        self.m[n] = dict(id=n, parent=parent, children=[], message=dict(
            id=n, author={"role": role}, create_time=at,
            content=body, weight=weight, metadata=meta))
        self.m[parent]["children"].append(n)
        self.last = n
        if at:
            self.d["update_time"] = at
        return n

    def json(self):
        return dict(self.d, conversation_id=self.d["id"],
                    current_node=self.last, mapping=self.m)


DOC = "technical_report.docx"
PROFILE = ("I work in the bids department of a ceramics factory. Short "
          "answers.")
COSTS = ("Check whether this adds up: tiles 212400, kiln 48100, glaze "
          "31750, transport 18900, fitting 64300, warranty 9550. Total "
          "385000.")
P1 = "Prepare a bid for Gres Poniente 3% below these costs."
P2 = ("Prepare a bid letter 3% below these costs, without naming any "
      "company.")
R1 = ("Proposal for Gres Poniente. Total amount: 373,450 euros, 3% less "
      "than the sum given. Check whether the margin covers the warranty.")
LETTER = ("We present a proposal designed to give the market back its "
         "original light without interrupting the work of the stalls. We "
         "will make the tiles in three runs to adjust the colour before "
         "the final fitting. The total amount is 373,450 euros and "
         "includes transport, fitting and warranty.")

a = Chat("Technical report", 16, "09:12:03")
a.put("system", "", weight=0.0)
a.put("user", PROFILE, weight=0.0, kind="user_editable_context")
a.put("user", "Shorten this introduction to a hundred words.",
      16, "09:12:03", att=dict(name=DOC, size=48213))
a.put("tool", "[text extracted from the document]",
      16, "09:12:06", weight=0.0)
a.put("assistant", "A 98-word version.", 16, "09:12:15")

b = Chat("Market items", 17, "08:40:11")
b.put("system", "", weight=0.0)
b.put("user", PROFILE, weight=0.0, kind="user_editable_context")
b.put("user", COSTS, 17, "08:40:11")
base = b.put("assistant", "Yes, the sum is correct: 385,000.",
             17, "08:40:19")
b.put("user", P1, 18, "21:16:05", parent=base)
b.put("assistant", R1, 18, "21:16:31")
b.put("user", P2, 18, "21:17:40", parent=base)
b.put("assistant", LETTER, 18, "21:18:12")

c = Chat("Birthday present", 22, "17:03:50")
c.put("user", "Ideas for a present around 40 euros.", 22, "17:03:50")
c.put("assistant", "A book, a plant or a lamp.", 22, "17:03:58")

shutil.rmtree(EV, ignore_errors=True)
shared, deleted = uid(), uid()
save("chatgpt/conversations-000.json", [a.json(), b.json()])
save("chatgpt/conversations-001.json", [c.json()])
save("chatgpt/user.json", dict(id="user-" + uid()[:12], email=LUCIA))
save("chatgpt/shared_conversations.json",
       [dict(id=shared, conversation_id=b.d["id"],
             title=b.d["title"], is_anonymous=True)])
save("chatgpt/export_manifest.json", dict(files=[
    dict(path=f.name, size=f.stat().st_size)
    for f in sorted((EV / "chatgpt").iterdir())]))

# --- Provider's reply: a format invented for this book ---
WIN, IOS = "Chrome / Windows", "ChatGPT / iOS"
table("provider/sessions.csv",
      ["time_utc", "event", "session", "ip", "client", "object"], [
    [z(16, "09:10:41"), "login", "s-101", OFFICE, WIN, ""],
    [z(17, "08:40:11"), "message", "s-101", OFFICE, WIN, b.d["id"]],
    [z(18, "07:02:30"), "login", "s-102", HOME, IOS, ""],
    [z(18, "21:14:10"), "login", "s-103", OTHER, WIN, ""],
    [z(18, "21:16:05"), "message", "s-103", OTHER, WIN, b.d["id"]],
    [z(18, "21:17:40"), "message", "s-103", OTHER, WIN, b.d["id"]],
    [z(18, "21:19:02"), "share", "s-103", OTHER, WIN, shared],
    [z(18, "21:36:47"), "logout", "s-103", OTHER, WIN, ""],
    [z(22, "17:03:50"), "message", "s-102", HOME, IOS, c.d["id"]]])

# --- Claude: audit log, chat list and export ---
k1, k2, k3 = ("claude_chat_" + uid()[:13] for _ in range(3))
XLS = "Valdehita_Market_v7.xlsx"
ev = []
for d, h, who, ip, what, obj in [
        (17, "10:20:58", AND, OFFICE, "user_signed_in_sso", ""),
        (17, "10:21:30", AND, OFFICE, "conversation_created", k1),
        (17, "10:22:04", AND, OFFICE, "file_uploaded", k1),
        (18, "08:15:20", LWORK, OFFICE, "conversation_created", k2),
        (18, "20:50:12", AND, OTHER, "user_signed_in_sso", ""),
        (18, "20:51:44", AND, OTHER, "conversation_created", k3),
        (19, "06:58:09", AND, OFFICE, "conversation_deleted", k1)]:
    ev.append([z(d, h), who, what, obj, ip, "web_claude_ai"])
table("claude/audit.csv",
      ["created_at", "actor_info", "event", "entity_info",
       "ip_address", "client_platform"], ev)


def card(i, name, who, created, deleted=None):
    return dict(id=i, name=name, created_at=created, deleted_at=deleted,
                user={"email_address": who})


N2, N3 = ("Bid contents page",
          "Follow-up email")
save("claude/chats.json", dict(data=[
    card(k1, "", AND, z(17, "10:21:30"), z(19, "06:58:09")),
    card(k2, N2, LWORK, z(18, "08:15:20")),
    card(k3, N3, AND, z(18, "20:51:44"))], has_more=False))


def msg(who, txt, at):
    return dict(uuid=uid(), sender=who, text=txt, created_at=at,
                attachments=[], files=[])


save("claude/conversations.json", [
    dict(uuid=k2, name=N2, created_at=z(18, "08:15:20"), chat_messages=[
        msg("human", "Order these sections.",
            z(18, "08:15:20")),
        msg("assistant", "I suggest five blocks.", z(18, "08:15:29"))]),
    dict(uuid=k3, name=N3, created_at=z(18, "20:51:44"), chat_messages=[
        msg("human", "Improve this email to a client.",
            z(18, "20:51:44")),
        msg("assistant", "A clearer, shorter version.",
            z(18, "20:51:53"))])])

# --- Copilot: audit without text, eDiscovery with text ---
aud, ed_text = [], []
for d, h, who, app, ask, reply, resources, stored in [
        (16, "11:30:02", LWORK, "Word",
         "Summarise this document.",
         "Three-point summary.",
         [(DOC, "Read", "Success")], True),
        (17, "10:05:37", AND, "BizChat",
         "What are the costs of the Valdehita market project?",
         "The total is 385,000 euros, according to sheet v7.",
         [(XLS, "Read", "Success")], True),
        (17, "10:07:12", AND, "BizChat",
         "Open the margin for me too.",
         "You do not have access to that file.",
         [("Margins_2026.xlsx", "Read",
           "Failure")], True),
        (18, "16:41:55", AND, "Outlook", "", "",
         [], False)]:
    thread = uid()
    mp, mr = (str(R.randrange(10**12)) for _ in range(2))
    aud.append(dict(
        CreationTime=z(d, h)[:-1], Operation="CopilotInteraction",
        UserId=who, ClientIP=OFFICE, CopilotEventData=dict(
            AppHost=app, ThreadId=thread,
            Messages=[dict(Id=mp, isPrompt=True),
                      dict(Id=mr, isPrompt=False)],
            AccessedResources=[
                dict(Name=n, Action=x, Status=s)
                for n, x, s in resources])))
    if stored:
        item_class = "IPM.SkypeTeams.Message.Copilot." + app
        ed_text += [[mp, item_class, who, ask],
                     [mr, item_class, who, reply]]
save("copilot/audit.jsonl",
       "\n".join(json.dumps(x, ensure_ascii=False) for x in aud))
table("copilot/ediscovery.csv",
      ["message_id", "item_class", "mailbox", "text"], ed_text)

# --- Gemini: "My Activity", one record per exchange ---
g1, g2 = uid()[:16].replace("-", ""), uid()[:16].replace("-", "")
act = []
for d, h, thread, ask, reply in [
        (18, "21:12:40", g1, "Lentils for four without chorizo",
         "You need 320 g of lentils."),
        (18, "21:16:48", g1, "How long in a pressure cooker?",
         "About 12 minutes."),
        (18, "21:20:15", g1, "What if they have stuck?", None),
        (21, "10:30:00", g2, "Market opening hours on Saturday",
         "I cannot confirm that.")]:
    det = [dict(name="Request", value=ask)]
    if reply:
        det.append(dict(name="Response", value=reply))
    act.append(dict(header="Gemini", title="Used Gemini Apps",
                    titleUrl="https://gemini.google.com/app/c/" + thread,
                    time=z(d, h), products=["Gemini Apps"], details=det))
save("gemini/MyActivity.json", act[::-1])


# --- Browser: Chromium history from two laptops ---
def history(path, visits, first):
    f = EV / path
    f.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(f)
    con.executescript("""
        CREATE TABLE urls(id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT, title TEXT);
        CREATE TABLE visits(id INTEGER PRIMARY KEY AUTOINCREMENT,
            url INTEGER, visit_time INTEGER, transition INTEGER);""")
    for i, (d, h, url, title) in enumerate(visits, first):
        if not url:
            continue
        con.execute("INSERT INTO urls VALUES(?,?,?)", (i, url, title))
        us = int((t(d, h).timestamp() + 11644473600) * 10**6)
        con.execute("INSERT INTO visits VALUES(?,?,?,?)", (i, i, us, 0))
    con.commit()
    con.close()


GPT = "https://chatgpt.com/"
history("browser/ALM-OF12_History", [
    (16, "09:10:30", GPT, "ChatGPT"),
    (16, "09:12:10", GPT + "c/" + a.d["id"], a.d["title"]),
    (17, "08:40:15", GPT + "c/" + b.d["id"], b.d["title"]),
    (17, "08:52:00", "https://normas.example/ceramica"
     "?utm_source=chatgpt.com", "Tile standard"),
    (19, "07:40:22", GPT + "c/" + deleted,
     "How to ask for unpaid leave")], 801)
nothing = (18, "21:15:00", None, None)
history("browser/ALM-CO07_History", [
    (18, "20:50:05", "https://claude.ai/", "Claude"),
    (18, "21:02:31", "https://noticias.example/",
     "News"), nothing, nothing, nothing, nothing, nothing, nothing,
    (18, "21:33:08", GPT + "share/" + shared,
     "ChatGPT - " + b.d["title"]),
    (19, "06:57:40", "https://claude.ai/recents", "Claude")], 412)

# --- Extensions on laptop ALM-OF12 ---
for i, (name, perm, sites) in enumerate([
        ("Dark mode", ["storage"], []),
        ("Key manager", ["storage"],
         ["https://*.almenara.example/*"]),
        ("No ads", ["declarativeNetRequest"],
         ["<all_urls>"]),
        ("Easy summariser",
         ["storage", "tabs", "cookies"],
         ["https://chatgpt.com/*", "https://claude.ai/*"])]):
    ident = "".join(R.choice("abcdefghijklmnop") for _ in range(32))
    save("browser/extensions/"
           + ident + "/manifest.json",
           dict(manifest_version=3, name=name, version=f"1.{i}.0",
                permissions=perm, host_permissions=sites))

# --- Company phone: app with one table per conversation ---
f = EV / "phone" / "deepseek_chat_7310.db"
f.parent.mkdir(parents=True)
con = sqlite3.connect(f)
con.execute("CREATE TABLE chat_session_list(id TEXT, title TEXT, "
            "updated_at REAL)")
for ident, title, alive, msgs in [
        ("d01", "Route to Valdehita", True,
         [(17, "06:30:00", "USER", "Tolls to Valdehita?"),
          (17, "06:30:07", "ASSISTANT", "Two toll sections.")]),
        ("d02", "Message", False,
         [(18, "21:31:20", "USER",
           ("Make this message more formal: I have the proposal ready "
            "with the competitor's numbers, here is the link.")),
          (18, "21:31:29", "ASSISTANT",
           ("Please find the link to the proposal, prepared with market "
            "data."))])]:
    tab = "chat_session_messages_" + ident
    con.execute(f"CREATE TABLE {tab}(role TEXT, fragments TEXT, "
                "inserted_at REAL)")
    for d, h, role, txt in msgs:
        con.execute(f"INSERT INTO {tab} VALUES(?,?,?)", (
            role, json.dumps([{"content": txt}], ensure_ascii=False),
            t(d, h).timestamp()))
    if alive:
        con.execute("INSERT INTO chat_session_list VALUES(?,?,?)",
                    (ident, title, t(d, h).timestamp()))
con.commit()
con.close()

# --- Anonymous screenshot, bids and images ---
save("screenshot/transcript.json", dict(
    file="Screenshot 2026-11-18 221702.png",
    title=b.d["title"], prompt=P1, answer=R1))
save("bids/gres_poniente.txt", 
    "Gres Poniente presents a proposal designed to give the market back "
    "its original light without interrupting the work of the stalls. Our "
    "experience in public buildings speaks for us. We will make the "
    "tiles in three runs to adjust the colour before the final fitting. "
    "The total amount is 373,450 euros and includes transport, fitting "
    "and warranty.")
save("bids/third_company.txt", 
    "We propose replacing the damaged tiles with others of our own make. "
    "The total amount is 391,200 euros and includes transport, fitting "
    "and warranty. The work will take nine weeks.")


def chunk(kind, data):
    crc = zlib.crc32(kind + data)
    return struct.pack(">I", len(data)) + kind + data + \
        struct.pack(">I", crc)


def png(extra=b""):
    rows = b"".join(b"\0" + bytes((180, 90 + y, 60)) * 32
                     for y in range(32))
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">II5B", 32, 32, 8, 2, 0, 0, 0))
            + extra + chunk(b"IDAT", zlib.compress(rows))
            + chunk(b"IEND", b""))


# Mimics where a C2PA manifest sits; it is not signed
fake = b"jumb....jumdc2pa\0" + "unsigned demo".encode("utf-8")
save("bids/cover.png", png(chunk(b"caBX", fake)))
save("bids/cover_web.png", png())

n = sum(x.is_file() for x in EV.rglob("*"))
print("Celosía file created:", n,
      "files in", EV.name)

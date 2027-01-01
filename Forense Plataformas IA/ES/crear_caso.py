# Genera el expediente Celosía. AVISO: contiene la solución.
# Personas, empresas, cuentas e identificadores son inventados.
import csv, json, random, shutil, sqlite3, struct, zlib
from datetime import datetime, timezone
from comun import EV

R = random.Random(20261118)
LUCIA = "lucia.ferrer@correo.example"
LEMP = "lferrer@almenara.example"
AND = "avidal@almenara.example"
OFI, CASA, OTRA = "198.51.100.24", "192.0.2.77", "203.0.113.58"


def uid():
    h = f"{R.getrandbits(128):032x}"
    return "-".join((h[:8], h[8:12], h[12:16], h[16:20], h[20:]))


def t(dia, hms):
    h, m, s = map(int, hms.split(":"))
    return datetime(2026, 11, dia, h, m, s, tzinfo=timezone.utc)


def z(dia, hms):
    return t(dia, hms).strftime("%Y-%m-%dT%H:%M:%SZ")


def guarda(ruta, dato):
    f = EV / ruta
    f.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(dato, bytes):
        f.write_bytes(dato)
    elif isinstance(dato, str):
        f.write_bytes(dato.encode("utf-8"))
    else:
        s = json.dumps(dato, ensure_ascii=False, indent=1)
        f.write_bytes(s.encode("utf-8"))


def tabla(ruta, campos, filas):
    f = EV / ruta
    f.parent.mkdir(parents=True, exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="") as g:
        w = csv.writer(g, lineterminator="\n")
        w.writerow(campos)
        w.writerows(filas)


# --- ChatGPT: cada conversación es un árbol de nodos ---
class Chat:
    def __init__(self, titulo, dia, hms):
        self.raiz = uid()
        self.m = {self.raiz: dict(id=self.raiz, parent=None,
                                  children=[], message=None)}
        self.d = dict(id=uid(), title=titulo,
                      create_time=t(dia, hms).timestamp())
        self.ult = self.raiz

    def pon(self, rol, txt, dia=None, hms=None, padre=None, peso=1.0,
            tipo="text", adj=None):
        n, padre = uid(), padre or self.ult
        cont = {"content_type": tipo}
        if tipo == "user_editable_context":
            cont["user_profile"] = txt
        else:
            cont["parts"] = [txt]
        meta = {}
        if adj:
            meta["attachments"] = [dict(id="file-" + uid()[:8], **adj)]
        if rol == "assistant":
            meta["model_slug"] = "gpt-x"
        cuando = t(dia, hms).timestamp() if dia else None
        self.m[n] = dict(id=n, parent=padre, children=[], message=dict(
            id=n, author={"role": rol}, create_time=cuando,
            content=cont, weight=peso, metadata=meta))
        self.m[padre]["children"].append(n)
        self.ult = n
        if cuando:
            self.d["update_time"] = cuando
        return n

    def json(self):
        return dict(self.d, conversation_id=self.d["id"],
                    current_node=self.ult, mapping=self.m)


DOC = "memoria_tecnica.docx"
PERFIL = ("Trabajo en el departamento de ofertas de una fábrica de "
          "cerámica. Respuestas breves.")
COSTES = ("Comprueba si cuadra la suma: piezas 212400, horno 48100, "
          "esmalte 31750, transporte 18900, montaje 64300, garantía "
          "9550. Total 385000.")
P1 = ("Prepara una oferta para Gres Poniente un 3 % por debajo de estos "
      "costes.")
P2 = ("Prepara una carta de oferta un 3 % por debajo de estos costes, "
      "sin nombrar a ninguna empresa.")
R1 = ("Propuesta para Gres Poniente. Importe total: 373.450 euros, un 3 "
      "% menos que la suma indicada. Conviene revisar si el margen cubre "
      "la garantía.")
CARTA = ("Presentamos una propuesta pensada para que el mercado recupere "
         "su luz original sin interrumpir la actividad de los puestos. "
         "Fabricaremos las piezas en tres series para ajustar el color "
         "antes de la colocación definitiva. El importe total asciende a "
         "373.450 euros e incluye transporte, montaje y garantía.")

a = Chat("Memoria técnica", 16, "09:12:03")
a.pon("system", "", peso=0.0)
a.pon("user", PERFIL, peso=0.0, tipo="user_editable_context")
a.pon("user", "Acorta esta introducción a cien palabras.",
      16, "09:12:03", adj=dict(name=DOC, size=48213))
a.pon("tool", "[texto extraído del documento]",
      16, "09:12:06", peso=0.0)
a.pon("assistant", "Una versión de 98 palabras.", 16, "09:12:15")

b = Chat("Partidas del mercado", 17, "08:40:11")
b.pon("system", "", peso=0.0)
b.pon("user", PERFIL, peso=0.0, tipo="user_editable_context")
b.pon("user", COSTES, 17, "08:40:11")
base = b.pon("assistant", "Sí, la suma es correcta: 385.000.",
             17, "08:40:19")
b.pon("user", P1, 18, "21:16:05", padre=base)
b.pon("assistant", R1, 18, "21:16:31")
b.pon("user", P2, 18, "21:17:40", padre=base)
b.pon("assistant", CARTA, 18, "21:18:12")

c = Chat("Regalo de cumpleaños", 22, "17:03:50")
c.pon("user", "Ideas para un regalo de unos 40 euros.", 22, "17:03:50")
c.pon("assistant", "Un libro, una planta o una lámpara.", 22, "17:03:58")

shutil.rmtree(EV, ignore_errors=True)
compartido, borrado = uid(), uid()
guarda("chatgpt/conversations-000.json", [a.json(), b.json()])
guarda("chatgpt/conversations-001.json", [c.json()])
guarda("chatgpt/user.json", dict(id="user-" + uid()[:12], email=LUCIA))
guarda("chatgpt/shared_conversations.json",
       [dict(id=compartido, conversation_id=b.d["id"],
             title=b.d["title"], is_anonymous=True)])
guarda("chatgpt/export_manifest.json", dict(files=[
    dict(path=f.name, size=f.stat().st_size)
    for f in sorted((EV / "chatgpt").iterdir())]))

# --- Respuesta del proveedor: formato inventado para este libro ---
WIN, IOS = "Chrome / Windows", "ChatGPT / iOS"
tabla("proveedor/sesiones.csv",
      ["time_utc", "event", "session", "ip", "client", "object"], [
    [z(16, "09:10:41"), "login", "s-101", OFI, WIN, ""],
    [z(17, "08:40:11"), "message", "s-101", OFI, WIN, b.d["id"]],
    [z(18, "07:02:30"), "login", "s-102", CASA, IOS, ""],
    [z(18, "21:14:10"), "login", "s-103", OTRA, WIN, ""],
    [z(18, "21:16:05"), "message", "s-103", OTRA, WIN, b.d["id"]],
    [z(18, "21:17:40"), "message", "s-103", OTRA, WIN, b.d["id"]],
    [z(18, "21:19:02"), "share", "s-103", OTRA, WIN, compartido],
    [z(18, "21:36:47"), "logout", "s-103", OTRA, WIN, ""],
    [z(22, "17:03:50"), "message", "s-102", CASA, IOS, c.d["id"]]])

# --- Claude: registro de auditoría, lista y exportación ---
k1, k2, k3 = ("claude_chat_" + uid()[:13] for _ in range(3))
XLS = "Mercado_Valdehita_v7.xlsx"
ev = []
for d, h, quien, ip, que, obj in [
        (17, "10:20:58", AND, OFI, "user_signed_in_sso", ""),
        (17, "10:21:30", AND, OFI, "conversation_created", k1),
        (17, "10:22:04", AND, OFI, "file_uploaded", k1),
        (18, "08:15:20", LEMP, OFI, "conversation_created", k2),
        (18, "20:50:12", AND, OTRA, "user_signed_in_sso", ""),
        (18, "20:51:44", AND, OTRA, "conversation_created", k3),
        (19, "06:58:09", AND, OFI, "conversation_deleted", k1)]:
    ev.append([z(d, h), quien, que, obj, ip, "web_claude_ai"])
tabla("claude/auditoria.csv",
      ["created_at", "actor_info", "event", "entity_info",
       "ip_address", "client_platform"], ev)


def ficha(i, nombre, quien, creado, borrado=None):
    return dict(id=i, name=nombre, created_at=creado, deleted_at=borrado,
                user={"email_address": quien})


N2, N3 = ("Índice de la oferta",
          "Correo de seguimiento")
guarda("claude/chats.json", dict(data=[
    ficha(k1, "", AND, z(17, "10:21:30"), z(19, "06:58:09")),
    ficha(k2, N2, LEMP, z(18, "08:15:20")),
    ficha(k3, N3, AND, z(18, "20:51:44"))], has_more=False))


def msj(quien, txt, cuando):
    return dict(uuid=uid(), sender=quien, text=txt, created_at=cuando,
                attachments=[], files=[])


guarda("claude/conversations.json", [
    dict(uuid=k2, name=N2, created_at=z(18, "08:15:20"), chat_messages=[
        msj("human", "Ordena estos apartados.",
            z(18, "08:15:20")),
        msj("assistant", "Propongo cinco bloques.", z(18, "08:15:29"))]),
    dict(uuid=k3, name=N3, created_at=z(18, "20:51:44"), chat_messages=[
        msj("human", "Mejora este correo a un cliente.",
            z(18, "20:51:44")),
        msj("assistant", "Versión más clara y breve.",
            z(18, "20:51:53"))])])

# --- Copilot: auditoría sin texto y eDiscovery con texto ---
aud, texto_ed = [], []
for d, h, quien, app, preg, resp, recursos, guardado in [
        (16, "11:30:02", LEMP, "Word",
         "Resume este documento.",
         "Resumen en tres puntos.",
         [(DOC, "Read", "Success")], True),
        (17, "10:05:37", AND, "BizChat",
         "¿Qué costes tiene el proyecto del mercado de Valdehita?",
         "El total es de 385.000 euros, según la hoja v7.",
         [(XLS, "Read", "Success")], True),
        (17, "10:07:12", AND, "BizChat",
         "Ábreme también el margen.",
         "No tienes acceso a ese archivo.",
         [("Margenes_2026.xlsx", "Read",
           "Failure")], True),
        (18, "16:41:55", AND, "Outlook", "", "",
         [], False)]:
    hilo = uid()
    mp, mr = (str(R.randrange(10**12)) for _ in range(2))
    aud.append(dict(
        CreationTime=z(d, h)[:-1], Operation="CopilotInteraction",
        UserId=quien, ClientIP=OFI, CopilotEventData=dict(
            AppHost=app, ThreadId=hilo,
            Messages=[dict(Id=mp, isPrompt=True),
                      dict(Id=mr, isPrompt=False)],
            AccessedResources=[
                dict(Name=n, Action=x, Status=s)
                for n, x, s in recursos])))
    if guardado:
        clase = "IPM.SkypeTeams.Message.Copilot." + app
        texto_ed += [[mp, clase, quien, preg],
                     [mr, clase, quien, resp]]
guarda("copilot/auditoria.jsonl",
       "\n".join(json.dumps(x, ensure_ascii=False) for x in aud))
tabla("copilot/ediscovery.csv",
      ["message_id", "item_class", "mailbox", "text"], texto_ed)

# --- Gemini: «Mi actividad», un registro por intercambio ---
g1, g2 = uid()[:16].replace("-", ""), uid()[:16].replace("-", "")
act = []
for d, h, hilo, preg, resp in [
        (18, "21:12:40", g1, "Lentejas para cuatro sin chorizo",
         "Necesitas 320 g de lentejas."),
        (18, "21:16:48", g1, "¿Cuánto tiempo en olla rápida?",
         "Unos 12 minutos."),
        (18, "21:20:15", g1, "¿Y si se me han pegado?", None),
        (21, "10:30:00", g2, "Horario del mercado el sábado",
         "No puedo confirmarlo.")]:
    det = [dict(name="Request", value=preg)]
    if resp:
        det.append(dict(name="Response", value=resp))
    act.append(dict(header="Gemini", title="Used Gemini Apps",
                    titleUrl="https://gemini.google.com/app/c/" + hilo,
                    time=z(d, h), products=["Gemini Apps"], details=det))
guarda("gemini/MyActivity.json", act[::-1])


# --- Navegador: historial de Chromium de dos portátiles ---
def historial(ruta, visitas, primero):
    f = EV / ruta
    f.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(f)
    con.executescript("""
        CREATE TABLE urls(id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT, title TEXT);
        CREATE TABLE visits(id INTEGER PRIMARY KEY AUTOINCREMENT,
            url INTEGER, visit_time INTEGER, transition INTEGER);""")
    for i, (d, h, url, tit) in enumerate(visitas, primero):
        if not url:
            continue
        con.execute("INSERT INTO urls VALUES(?,?,?)", (i, url, tit))
        us = int((t(d, h).timestamp() + 11644473600) * 10**6)
        con.execute("INSERT INTO visits VALUES(?,?,?,?)", (i, i, us, 0))
    con.commit()
    con.close()


GPT = "https://chatgpt.com/"
historial("navegador/ALM-OF12_History", [
    (16, "09:10:30", GPT, "ChatGPT"),
    (16, "09:12:10", GPT + "c/" + a.d["id"], a.d["title"]),
    (17, "08:40:15", GPT + "c/" + b.d["id"], b.d["title"]),
    (17, "08:52:00", "https://normas.example/ceramica"
     "?utm_source=chatgpt.com", "Norma de baldosas"),
    (19, "07:40:22", GPT + "c/" + borrado,
     "Cómo pedir una excedencia")], 801)
nada = (18, "21:15:00", None, None)
historial("navegador/ALM-CO07_History", [
    (18, "20:50:05", "https://claude.ai/", "Claude"),
    (18, "21:02:31", "https://noticias.example/",
     "Noticias"), nada, nada, nada, nada, nada, nada,
    (18, "21:33:08", GPT + "share/" + compartido,
     "ChatGPT - " + b.d["title"]),
    (19, "06:57:40", "https://claude.ai/recents", "Claude")], 412)

# --- Extensiones del portátil ALM-OF12 ---
for i, (nom, perm, sitios) in enumerate([
        ("Modo oscuro", ["storage"], []),
        ("Gestor de claves", ["storage"],
         ["https://*.almenara.example/*"]),
        ("Sin anuncios", ["declarativeNetRequest"],
         ["<all_urls>"]),
        ("Resumidor fácil",
         ["storage", "tabs", "cookies"],
         ["https://chatgpt.com/*", "https://claude.ai/*"])]):
    ident = "".join(R.choice("abcdefghijklmnop") for _ in range(32))
    guarda("navegador/extensiones/"
           + ident + "/manifest.json",
           dict(manifest_version=3, name=nom, version=f"1.{i}.0",
                permissions=perm, host_permissions=sitios))

# --- Móvil de empresa: aplicación con tablas por conversación ---
f = EV / "movil" / "deepseek_chat_7310.db"
f.parent.mkdir(parents=True)
con = sqlite3.connect(f)
con.execute("CREATE TABLE chat_session_list(id TEXT, title TEXT, "
            "updated_at REAL)")
for ident, tit, vive, mens in [
        ("d01", "Ruta a Valdehita", True,
         [(17, "06:30:00", "USER", "¿Peajes hasta Valdehita?"),
          (17, "06:30:07", "ASSISTANT", "Dos tramos de pago.")]),
        ("d02", "Mensaje", False,
         [(18, "21:31:20", "USER",
           ("Haz más formal este mensaje: tengo lista la propuesta con "
            "los números de la competencia, te paso el enlace.")),
          (18, "21:31:29", "ASSISTANT",
           ("Le remito el enlace a la propuesta, elaborada con datos de "
            "mercado."))])]:
    tab = "chat_session_messages_" + ident
    con.execute(f"CREATE TABLE {tab}(role TEXT, fragments TEXT, "
                "inserted_at REAL)")
    for d, h, rol, txt in mens:
        con.execute(f"INSERT INTO {tab} VALUES(?,?,?)", (
            rol, json.dumps([{"content": txt}], ensure_ascii=False),
            t(d, h).timestamp()))
    if vive:
        con.execute("INSERT INTO chat_session_list VALUES(?,?,?)",
                    (ident, tit, t(d, h).timestamp()))
con.commit()
con.close()

# --- Captura anónima, ofertas e imágenes ---
guarda("captura/transcripcion.json", dict(
    file="Captura de pantalla 2026-11-18 221702.png",
    title=b.d["title"], prompt=P1, answer=R1))
guarda("ofertas/gres_poniente.txt", 
    "Gres Poniente presenta una propuesta pensada para que el mercado "
    "recupere su luz original sin interrumpir la actividad de los "
    "puestos. Nuestra experiencia en edificios públicos nos avala. "
    "Fabricaremos las piezas en tres series para ajustar el color antes "
    "de la colocación definitiva. El importe total asciende a 373.450 "
    "euros e incluye transporte, montaje y garantía.")
guarda("ofertas/tercera_empresa.txt", 
    "Proponemos sustituir las piezas dañadas por otras de fabricación "
    "propia. El importe total asciende a 391.200 euros e incluye "
    "transporte, montaje y garantía. Los trabajos durarán nueve semanas.")


def trozo(tipo, datos):
    crc = zlib.crc32(tipo + datos)
    return struct.pack(">I", len(datos)) + tipo + datos + \
        struct.pack(">I", crc)


def png(extra=b""):
    filas = b"".join(b"\0" + bytes((180, 90 + y, 60)) * 32
                     for y in range(32))
    return (b"\x89PNG\r\n\x1a\n"
            + trozo(b"IHDR", struct.pack(">II5B", 32, 32, 8, 2, 0, 0, 0))
            + extra + trozo(b"IDAT", zlib.compress(filas))
            + trozo(b"IEND", b""))


# Imita la posición de un manifiesto C2PA; no está firmado
falso = b"jumb....jumdc2pa\0" + "demostración sin firma".encode("utf-8")
guarda("ofertas/portada.png", png(trozo(b"caBX", falso)))
guarda("ofertas/portada_web.png", png())

n = sum(x.is_file() for x in EV.rglob("*"))
print("Expediente Celosía creado:", n,
      "archivos en", EV.name)

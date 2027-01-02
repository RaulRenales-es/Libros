import hashlib
from comun import *

acta = lee_csv("custodia.csv")
copiado = next(x["recibido_utc"] for x in acta if x["aporta"] == "bruno")
copiado = datetime.fromisoformat(copiado.replace("Z", "+00:00"))
prueba = (EV / "ivan" / "captura.png").read_bytes()
for tp, txt, n, dura, ini, borrado, js in sql(SIGNAL, """
        SELECT type, body, sent_at, expireTimer,
               expirationStartTimestamp, isErased, json
        FROM messages ORDER BY sent_at"""):
    fin = ms(ini + dura * 1000)
    print(hora(ms(n)), tp, "|", "[eliminado para todos]"
          if borrado else txt)
    print("   ", "caducaba", hora(fin), "|",
          "copiado", hora(copiado),
          "<- seguía ahí" if copiado > fin else "")
    for a in json.loads(js)["attachments"]:
        f = (SIGNAL.parent / "attachments.noindex" / a["path"])
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        print("   ", a["fileName"], a["size"], h[:16])
        print("   ", "¿Es la captura del juzgado?",
              h == hashlib.sha256(prueba).hexdigest())

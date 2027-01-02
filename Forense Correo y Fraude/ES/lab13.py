from comun import *

ASU = {str(m["Message-ID"]).strip("<>"): (n, str(m["Subject"]))
       for n, m in correos()}
S, AC, H = "sesion", "accion", "hora"
MSG = "mensaje"
for r in lee_jsonl("auditoria.jsonl"):
    extra = {k: v for k, v in r.items() if k not in (H, S, AC)}
    if MSG in extra:
        extra = " ".join(ASU[extra[MSG]])
    elif extra:
        extra = "".join(f"\n      {k}: {v}" for k, v in extra.items())
    print(hora(r[H]), r[S], r[AC], extra or "")

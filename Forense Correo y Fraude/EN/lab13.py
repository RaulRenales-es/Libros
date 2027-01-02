from common import *

SUBJ = {str(m["Message-ID"]).strip("<>"): (n, str(m["Subject"]))
       for n, m in mails()}
S, AC, H = "session", "action", "time"
MSG = "message"
for r in read_jsonl("audit.jsonl"):
    extra = {k: v for k, v in r.items() if k not in (H, S, AC)}
    if MSG in extra:
        extra = " ".join(SUBJ[extra[MSG]])
    elif extra:
        extra = "".join(f"\n      {k}: {v}" for k, v in extra.items())
    print(stamp(r[H]), r[S], r[AC], extra or "")

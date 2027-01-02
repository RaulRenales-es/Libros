from common import *
from mailsig import check, tags, spf, zone

Z = zone()


def policy_of(dom):
    # Climbs the DNS tree until it finds DMARC records
    p, found = dom.split("."), []
    for i in range(len(p)):
        n = ".".join(p[i:])
        r = tags(Z.get("_dmarc." + n, ""))
        if r:
            found.append((n, r))
    return found[-1] if found else (dom, {})


for name, m in mails():
    visible = domain_of(address(m, "From"))
    org, reg = policy_of(visible)
    envelope = domain_of(str(m["Return-Path"]).strip("<> "))
    a_spf = (spf(envelope, entry(m)[1]) == "pass"
             and policy_of(envelope)[0] == org)
    a_dkim = any(v and policy_of(d)[0] == org
                 for d, _, v in check(raw(name)))
    res = ("pass" if a_spf or a_dkim else "fail") if reg else "none"
    says = re.search(r"dmarc=(\w+)", str(m["Authentication-Results"]))[1]
    assert res == says
    print(name, f"{visible:<24}", "SPF", "+" if a_spf else "-", "DKIM",
          "+" if a_dkim else "-", f"dmarc={res}", f"p={reg.get('p', '·')}")

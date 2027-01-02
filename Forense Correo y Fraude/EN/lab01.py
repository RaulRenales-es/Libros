import hashlib
from common import *

listing = ""
for p in sorted(x for x in EV.rglob("*") if x.is_file()):
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    name = p.relative_to(EV).as_posix()
    listing += f"{h}  {name}\n"
    print(h[:16] + "…", f"{p.stat().st_size:>6}", name)
print("hash of the list:")
print(hashlib.sha256(listing.encode()).hexdigest())

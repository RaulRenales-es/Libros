"""Descomprime el volcado y comprueba su SHA-256.
Decompresses the memory image and checks its SHA-256."""
import hashlib
import lzma
import shutil
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ESPERADO = "c7362a44be5221fdea9e2c1e8c0f9560fd756e11ecd8ffe3608726fa2f34d746"
destino = AQUI / "bn-archivo01.raw"
with lzma.open(AQUI / "bn-archivo01.raw.xz") as e, destino.open("wb") as s:
    shutil.copyfileobj(e, s, 1 << 20)
with destino.open("rb") as f:
    h = hashlib.file_digest(f, "sha256").hexdigest() if hasattr(
        hashlib, "file_digest") else hashlib.sha256(f.read()).hexdigest()
print(destino.name, destino.stat().st_size, "bytes")
print("SHA-256", h, "OK" if h == ESPERADO else "ERROR")
raise SystemExit(h != ESPERADO)

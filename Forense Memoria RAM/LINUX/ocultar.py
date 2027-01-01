"""Desenlaza un proceso de la lista de tareas en una copia del volcado.
Unlinks a process from the task list in a copy of the image."""
import json, lzma, struct, sys
origen, destino, isf, fisica = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4], 16)
campo = json.load(lzma.open(isf))["user_types"]["task_struct"]["fields"]["tasks"]["offset"]
datos = bytearray(open(origen, "rb").read())
siguiente, anterior = struct.unpack_from("<QQ", datos, fisica + campo)
base = (int(sys.argv[5], 16) | 0xFFFF << 48) - fisica   # correspondencia directa / direct map
struct.pack_into("<Q", datos, anterior - base, siguiente)
struct.pack_into("<Q", datos, siguiente - base + 8, anterior)
open(destino, "wb").write(datos)
print("campo tasks:", hex(campo))

#!/usr/bin/env bash
# Crea la maquina virtual de demostracion y copia su memoria en pausa.
# Builds the demonstration virtual machine and copies its memory while paused.
# Requisitos / requirements (Ubuntu): gcc busybox-static cpio qemu-system-x86 python3
# Uso / usage: ./crear_vm.sh vmlinuz [salida.raw]
set -euo pipefail
nucleo=$(realpath "$1"); salida=$(realpath -m "${2:-nuevo.raw}")
aqui=$(cd "$(dirname "$0")" && pwd); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
mkdir -p "$t"/raiz/{bin,proc,sys,dev,tmp,opt}
gcc -static -Os -s -o "$t/raiz/bin/demo" "$aqui/demo.c"
cp "$(command -v busybox)" "$t/raiz/bin/busybox"
install -m 755 "$aqui/init.sh" "$t/raiz/init"
(cd "$t/raiz"; find . | cpio -o -H newc --quiet | gzip) > "$t/initrd.gz"
# la57=off: tablas de paginas de cuatro niveles / four-level page tables
qemu-system-x86_64 -m 128 -smp 1 -cpu max,la57=off -kernel "$nucleo" \
  -initrd "$t/initrd.gz" -append "console=ttyS0 panic=5 quiet" -net none \
  -display none -serial "file:$t/consola" -no-reboot \
  -monitor "unix:$t/monitor,server,nowait" &
for _ in $(seq 120); do grep -q LISTO "$t/consola" 2>/dev/null && break; sleep 1; done
grep -q LISTO "$t/consola" || { echo "La maquina no arranco / did not boot"; kill %1; exit 1; }
sleep 2
python3 - "$t/monitor" "$salida" <<'P'
import socket, sys, time
s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
for orden in ("stop", f'pmemsave 0 0x8000000 "{sys.argv[2]}"', "quit"):
    s.sendall((orden + "\n").encode())
    time.sleep(2)
P
wait
ls -l "$salida"

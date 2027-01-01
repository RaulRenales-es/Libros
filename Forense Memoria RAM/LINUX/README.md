# Laboratorio 16 · Lab 16: Volatility 3

**[Castellano](#castellano) · [English](#english)**

## Castellano

Volcado de la memoria de una máquina virtual Linux auténtica (Ubuntu, núcleo 6.8.0-149-generic, 128 MB), para el capítulo 21 de *Forense de memoria RAM*. Dentro se ejecutan programas **inofensivos** que imitan tres comportamientos: ejecución desde un archivo anónimo, una zona ejecutable con texto sospechoso y un compilador al vuelo.

Desde esta carpeta:

```bash
python descomprimir.py
python -m pip install volatility3==2.28.2
vol -s simbolos -f bn-archivo01.raw linux.pslist.PsList
vol -s simbolos -f bn-archivo01.raw linux.psscan.PsScan
vol -s simbolos -f bn-archivo01.raw linux.pidhashtable.PIDHashTable
vol -s simbolos -f bn-archivo01.raw linux.malware.process_spoofing.ProcessSpoofing
vol -s simbolos -f bn-archivo01.raw linux.sockstat.Sockstat
vol -s simbolos -f bn-archivo01.raw linux.malware.malfind.Malfind
```

El volcado descomprimido ocupa 128 MB.

| Archivo | Contenido |
|---|---|
| `bn-archivo01.raw.xz` | Volcado comprimido |
| `descomprimir.py` | Lo descomprime y comprueba su SHA-256 |
| `simbolos/` | Símbolos del núcleo para Volatility 3, creados con `dwarf2json` |
| `demo.c`, `init.sh` | Programas de demostración y arranque de la máquina |
| `crear_vm.sh` | Crea una máquina igual y copia su memoria (Linux con QEMU) |
| `ocultar.py` | Desenlaza un proceso de la lista en una copia del volcado |

**El proceso oculto es un montaje.** `sombra` se desenlazó en el volcado con `ocultar.py`, no dentro de la máquina en marcha. Los demás rastros son los que dejó el sistema.

Un volcado creado con `crear_vm.sh` tendrá otras direcciones y otro hash. Los símbolos solo sirven para el núcleo 6.8.0-149-generic.

## English

Memory image of a genuine Linux virtual machine (Ubuntu, kernel 6.8.0-149-generic, 128 MB), for chapter 21 of *RAM Forensics*. It runs **harmless** programs that imitate three behaviours: execution from an anonymous file, an executable region with suspicious text and an on-the-fly compiler.

From this folder:

```bash
python descomprimir.py
python -m pip install volatility3==2.28.2
vol -s simbolos -f bn-archivo01.raw linux.pslist.PsList
vol -s simbolos -f bn-archivo01.raw linux.psscan.PsScan
vol -s simbolos -f bn-archivo01.raw linux.pidhashtable.PIDHashTable
vol -s simbolos -f bn-archivo01.raw linux.malware.process_spoofing.ProcessSpoofing
vol -s simbolos -f bn-archivo01.raw linux.sockstat.Sockstat
vol -s simbolos -f bn-archivo01.raw linux.malware.malfind.Malfind
```

The decompressed image takes up 128 MB.

| File | Contents |
|---|---|
| `bn-archivo01.raw.xz` | Compressed image |
| `descomprimir.py` | Decompresses it and checks its SHA-256 |
| `simbolos/` | Kernel symbols for Volatility 3, created with `dwarf2json` |
| `demo.c`, `init.sh` | Demonstration programs and machine startup |
| `crear_vm.sh` | Builds an identical machine and copies its memory (Linux with QEMU) |
| `ocultar.py` | Unlinks a process from the list in a copy of the image |

**The hidden process is staged.** `sombra` was unlinked in the image with `ocultar.py`, not inside the running machine. The other traces are the ones the system left.

An image created with `crear_vm.sh` will have other addresses and another hash. The symbols only work for kernel 6.8.0-149-generic.

## Software incluido en el volcado / Software contained in the image

El volcado contiene en memoria software de terceros con su propia licencia, GPL-2.0: el núcleo de Linux de Ubuntu (paquete fuente `linux` 6.8.0-149.149) y BusyBox (`busybox` 1:1.36.1-6ubuntu3.1). El código fuente está en los [archivos de Ubuntu](http://archive.ubuntu.com/ubuntu/pool/main/).

The image contains third-party software in memory under its own licence, GPL-2.0: Ubuntu's Linux kernel (source package `linux` 6.8.0-149.149) and BusyBox (`busybox` 1:1.36.1-6ubuntu3.1). The source code is in the [Ubuntu archive](http://archive.ubuntu.com/ubuntu/pool/main/).

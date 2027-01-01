# Labs for “RAM Forensics”

Code for labs 1 to 15 of the book *RAM Forensics. Capture, hidden processes, injection and fileless malware*, by Raúl Renales Agüero. Lab 16, with Volatility 3 and a real memory image, is in [`../LINUX`](../LINUX/).

They all work on **the Salitre file**: a computer in Accounts has been connected to an unknown address for hours, the antivirus sees nothing and there is no suspicious file on the disk. Only memory is left.

> **The case is fictional, the image is synthetic and nothing is malicious.** A program generates the memory. Its page tables follow the four-level x86-64 format, but the system objects are a simplified version inspired by Windows. They teach the method; their offsets are no use on a real Windows system.

## Requirements

- Python 3.10 or later, with nothing else to install
- About 40 MB of free space

## Getting started

Open a terminal in this folder:

```bash
python make_case.py
python lab01.py
```

The generator creates `evidence/`. Then run the labs in order. On some systems the command is `python3`.

**Spoiler warning:** `make_case.py` contains the solution. Run it without reading it if you want to investigate without clues.

## Labs

| Program | What you practise | Chapter |
|---|---|:-:|
| [`lab01.py`](lab01.py) | Seal the image, check size and ranges | 6 |
| [`lab02.py`](lab02.py) | Work out which second each page comes from | 7 |
| [`lab03.py`](lab03.py) | Translate virtual addresses into physical ones | 8 |
| [`lab04.py`](lab04.py) | Search for text physically and per process | 9 |
| [`lab05.py`](lab05.py) | Walk the process list in both directions | 10 |
| [`lab06.py`](lab06.py) | Find a hidden process with a cross-view | 11 |
| [`lab07.py`](lab07.py) | Draw the tree and spot impostors | 12 |
| [`lab08.py`](lab08.py) | Assess executable regions with no file | 13 |
| [`lab09.py`](lab09.py) | Detect altered functions | 14 |
| [`lab10.py`](lab10.py) | Find threads that start outside every module | 15 |
| [`lab11.py`](lab11.py) | Extract an executable and decrypt its configuration | 16 |
| [`lab12.py`](lab12.py) | Unwrap a program stored in the registry | 17 |
| [`lab13.py`](lab13.py) | Find a hidden driver | 18 |
| [`lab14.py`](lab14.py) | Join memory connections and the proxy log | 19 |
| [`lab15.py`](lab15.py) | Build the timeline | 20 |

## Files

| File | Contents |
|---|---|
| `common.py` | Memory reader: address translation and objects |
| `make_case.py` | Case generator |
| `evidence/memory.raw` | 32 MiB physical memory image |
| `evidence/capture.json` | Capture notes |
| `evidence/pagefile.bin` | Pagefile fragment |
| `evidence/proxy.csv` | Proxy log |
| `evidence/disk/` | Copies of the installed programs |

## Common problems

**`FileNotFoundError` when running a lab.** Run `make_case.py` first and check that the terminal is in this folder.

**My hash does not match the book's.** The image is always generated identically. If it differs, check that you have not modified `make_case.py`.

**I open `memory.raw` with Volatility and it recognises nothing.** That is expected: it is not the memory of a commercial system. To use Volatility, take the image in [`../LINUX`](../LINUX/).

## Use

© 2027 Raúl Renales Agüero. The code is distributed under the [repository licence](../../LICENSE). The text of the book is not covered by it.

Only capture and examine systems you are authorised to examine.

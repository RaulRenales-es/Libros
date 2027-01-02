<p align="center"><img src="../assets/banner-en.png" alt="Cryptocurrency Forensics" width="100%"></p>

<p align="center">
<img alt="Python: 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-A8480A?style=for-the-badge&logo=python&logoColor=white">
<img alt="Labs: 18" src="https://img.shields.io/badge/Labs-18-2E1C0C?style=for-the-badge">
<img alt="Dependencies: none" src="https://img.shields.io/badge/Dependencies-none-75604A?style=for-the-badge">
<img alt="Offline: yes" src="https://img.shields.io/badge/Offline-yes-1F7A5C?style=for-the-badge">
</p>

<p align="center">
<a href="#-getting-started">🚀 Start</a> ·
<a href="#-labs">🧪 Labs</a> ·
<a href="#-the-case-file">📁 The case file</a> ·
<a href="#-troubleshooting">🛟 Help</a> ·
<a href="../ES/README.md">🇪🇸 Castellano</a>
</p>

Code for the 18 labs in the book ***Cryptocurrency Forensics**. Wallets, Transaction Tracing and Evidence for Court*, by Raúl Renales Agüero.

> **🪙 The starting point.** A company wakes up to an empty wallet. A tracing firm claims, with 99.9% reliability, that the money ended up with the finance director. The chart is very convincing. It is also wrong.

## 🚀 Getting started

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Criptomonedas/EN"
python make_case.py
python lab01.py
```

The generator creates the `evidence/` folder with 19 files. Then run the labs in order. On some systems the command is `python3`.

> [!WARNING]
> **Spoiler.** `make_case.py` contains the solution. Run it without reading it if you want to investigate without clues.

> [!CAUTION]
> **Do not send money to any address in the case, and do not use its seed phrases.** They are published: anyone could spend whatever reached them.

## 🧪 Labs

| | Program | What you practise | Chapter |
|:-:|---|---|:-:|
| 🔏 | [`lab01.py`](lab01.py) | Seal what you received | 3 |
| 🪙 | [`lab02.py`](lab02.py) | Read a Bitcoin transaction | 3 |
| ⛓️ | [`lab03.py`](lab03.py) | Prove that a transaction is in a block | 5 |
| 🔎 | [`lab04.py`](lab04.py) | Search a computer for addresses and phrases | 7 |
| 👁️ | [`lab05.py`](lab05.py) | Open a watch-only wallet | 8 |
| 🧩 | [`lab06.py`](lab06.py) | Recover the missing word | 9 |
| 🗝️ | [`lab07.py`](lab07.py) | Derive what a phrase controls | 9 |
| 🧭 | [`lab08.py`](lab08.py) | Follow the money and know when to stop | 11 |
| 🎯 | [`lab09.py`](lab09.py) | Put the change rule to the test | 12 |
| 🕸️ | [`lab10.py`](lab10.py) | Undo a cluster that accuses the wrong person | 12 |
| 📜 | [`lab11.py`](lab11.py) | Read token logs on Ethereum | 13 |
| 👯 | [`lab12.py`](lab12.py) | Find twin addresses | 13 |
| 🌉 | [`lab13.py`](lab13.py) | Measure chance in a chain hop | 14 |
| ⚖️ | [`lab14.py`](lab14.py) | Split mixed funds under four rules | 16 |
| 🏦 | [`lab15.py`](lab15.py) | Join the chain to an exchange account | 17 |
| 🔐 | [`lab16.py`](lab16.py) | Verify a seizure | 18 |
| 💶 | [`lab17.py`](lab17.py) | Value at three dates | 19 |
| 🕒 | [`lab18.py`](lab18.py) | Build the timeline | 20 |

## 📁 The case file

| Folder | Contents |
|---|---|
| `evidence/btc/` | Transactions and block headers |
| `evidence/eth/` | Ethereum transactions and logs |
| `evidence/tron/` | USDT movements on TRON |
| `evidence/paper/` | Handwritten backup, with one illegible word |
| `evidence/laptop/` | Files from laptop BL-07 |
| `evidence/cambrea/` | Exchange accounts, movements and logins |
| `evidence/company/` | Work order, remote support and RescataCoin report |
| `addresses.csv`, `prices.csv`, `seizure_record.json` | Address labels, prices and seizure record |

| Support program | What it does |
|---|---|
| [`common.py`](common.py) | Reads the evidence in the case file |
| [`keys.py`](keys.py) | Cryptography: curves, hashes and addresses. Run it to check it against the official examples |
| [`bip39.txt`](bip39.txt) | Official list of 2,048 English words |
| [`make_case.py`](make_case.py) | Generates the case file, always the same |

> [!NOTE]
> The case is **fictional and synthetic**. Keys, addresses and checksums are really calculated. The transactions imitate the format of explorers with fewer fields and do not exist on any chain. Learn the method from them, and expect differences in a real case.

## 🛟 Troubleshooting

<details>
<summary><strong>I get FileNotFoundError</strong></summary>

Run `make_case.py` first and check that the terminal is in this folder.

</details>

<details>
<summary><strong>A hash does not match the book</strong></summary>

The 19 files are always generated identically within each language. Check that you have not changed the generator and that you are using the folder for the edition you are reading: the ES and EN hashes differ.

</details>

<details>
<summary><strong>Can I use them with a real wallet?</strong></summary>

Do not type a real seed phrase into these programs: they are for learning and do not protect secrets in memory. For real transactions they are a starting point, but you will have to adapt how the data are read.

</details>

## ⚖️ Use

Only examine wallets, devices and accounts you are authorised to examine. Moving other people’s cryptocurrency may be a crime even if you mean to protect it.

© 2027 Raúl Renales Agüero. The code is distributed under the [repository licence](../../LICENSE). The text of the book is not covered by it. The marks mentioned belong to their owners, who took no part in this work.

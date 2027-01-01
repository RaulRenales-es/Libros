<p align="center"><img src="../assets/banner-en.png" alt="AI as Evidence" width="100%"></p>

<p align="center">
<img alt="Python: 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-B4235A?style=for-the-badge&logo=python&logoColor=white">
<img alt="Labs: 16" src="https://img.shields.io/badge/Labs-16-2A1038?style=for-the-badge">
<img alt="Dependencies: none" src="https://img.shields.io/badge/Dependencies-none-5A4565?style=for-the-badge">
<img alt="Offline: yes" src="https://img.shields.io/badge/Offline-yes-1F7A5C?style=for-the-badge">
</p>

<p align="center">
<a href="#-getting-started">🚀 Start</a> ·
<a href="#-labs">🧪 Labs</a> ·
<a href="#-the-case-file">📁 The case file</a> ·
<a href="#-troubleshooting">🛟 Help</a> ·
<a href="../ES/README.md">🇪🇸 Castellano</a>
</p>

Code for the 16 labs in the book ***AI as Evidence**. A Forensic Guide to ChatGPT, Claude, Copilot, Gemini and Other Platforms*, by Raúl Renales Agüero.

> **📸 The starting point.** An anonymous email carries a screenshot of a ChatGPT conversation. It seems to condemn an employee. She says it is fake. A colleague says he does not even use ChatGPT. Neither is telling the whole truth.

## 🚀 Getting started

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Plataformas IA/EN"
python make_case.py
python lab01.py
```

The generator creates the `evidence/` folder with 24 files. Then run the labs in order. On some systems the command is `python3`.

> [!WARNING]
> **Spoiler.** `make_case.py` contains the solution. Run it without reading it if you want to investigate without clues.

## 🧪 Labs

| | Program | What you practise | Chapter |
|:-:|---|---|:-:|
| 🔏 | [`lab01.py`](lab01.py) | Seal what you received and check the inventory | 6 |
| 📊 | [`lab02.py`](lab02.py) | Measure what each source covers | 8 |
| 🕒 | [`lab03.py`](lab03.py) | Bring five clocks into one | 8 |
| 🌳 | [`lab04.py`](lab04.py) | See the hidden branches of a conversation | 9 |
| 👻 | [`lab05.py`](lab05.py) | Bring out hidden messages and attachments | 9 |
| 🗑️ | [`lab06.py`](lab06.py) | Document a deleted conversation | 10 |
| 🧩 | [`lab07.py`](lab07.py) | Join the audit log with the content | 11 |
| 🧵 | [`lab08.py`](lab08.py) | Rebuild the threads from My Activity | 12 |
| 🌐 | [`lab09.py`](lab09.py) | Compare two browser histories | 14 |
| 🔌 | [`lab10.py`](lab10.py) | Find out which extension could read the chats | 15 |
| 📱 | [`lab11.py`](lab11.py) | Find orphan conversations on a phone | 17 |
| 🔑 | [`lab12.py`](lab12.py) | Cross-check sessions and IP addresses | 19 |
| 📸 | [`lab13.py`](lab13.py) | Test a screenshot | 20 |
| 📝 | [`lab14.py`](lab14.py) | Compare two texts against a control | 21 |
| 🖼️ | [`lab15.py`](lab15.py) | Look for C2PA credentials in an image | 21 |
| 🧭 | [`lab16.py`](lab16.py) | Build the timeline | 22 |

## 📁 The case file

| Folder | Contents |
|---|---|
| `evidence/chatgpt/` | Export of a personal account |
| `evidence/gemini/` | My Activity record |
| `evidence/claude/` | Company audit log, chat list and export |
| `evidence/copilot/` | Audit log and content search |
| `evidence/browser/` | History of two laptops, and extensions |
| `evidence/phone/` | Database of an AI app |
| `evidence/provider/` | Account sessions |
| `evidence/screenshot/` | Transcript of the anonymous image |
| `evidence/bids/` | Bids submitted, and images |

| Support program | What it does |
|---|---|
| [`common.py`](common.py) | Reads the formats in the case and converts their times |
| [`make_case.py`](make_case.py) | Generates the case file, always the same |

> [!NOTE]
> The case is **fictional and synthetic**. The files imitate the structure of real ones with fewer fields, and the provider record uses an invented format. Learn the method from them, and expect differences in a real case.

## 🛟 Troubleshooting

<details>
<summary><strong>I get FileNotFoundError</strong></summary>

Run `make_case.py` first and check that the terminal is in this folder.

</details>

<details>
<summary><strong>A hash does not match the book</strong></summary>

The three SQLite files store the library version in their header, so they may give a different hash on your computer, and the manifest hash will change with them. The other files should match.

</details>

<details>
<summary><strong>Can I use them with my own export?</strong></summary>

They are a starting point, but you will have to adapt them: platforms change their formats. Work on a copy, and only with your own accounts or with authorisation.

</details>

## ⚖️ Use

Access only accounts, devices and data you are authorised to access.

© 2027 Raúl Renales Agüero. The code is distributed under the [repository licence](../../LICENSE). The text of the book is not covered by it. The marks mentioned belong to their owners, who took no part in this work.

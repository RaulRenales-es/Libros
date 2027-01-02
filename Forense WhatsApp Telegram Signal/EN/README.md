<p align="center"><img src="../assets/banner-en.png" alt="WhatsApp, Telegram and Signal as Evidence" width="100%"></p>

<p align="center">
<img alt="Python: 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-C2410C?style=for-the-badge&logo=python&logoColor=white">
<img alt="Labs: 18" src="https://img.shields.io/badge/Labs-18-3B1710?style=for-the-badge">
<img alt="Dependencies: none" src="https://img.shields.io/badge/Dependencies-none-7A5A4C?style=for-the-badge">
<img alt="Offline: yes" src="https://img.shields.io/badge/Offline-yes-1F7A5C?style=for-the-badge">
</p>

<p align="center">
<a href="#-getting-started">🚀 Start</a> ·
<a href="#-labs">🧪 Labs</a> ·
<a href="#-the-case-file">📁 The case file</a> ·
<a href="#-troubleshooting">🛟 Help</a> ·
<a href="../ES/README.md">🇪🇸 Castellano</a>
</p>

Code for the 18 labs in the book ***WhatsApp, Telegram and Signal as Evidence**. A Forensic Guide to Chats, Voice Notes, Backups and Doctored Screenshots*, by Raúl Renales Agüero.

> **📸 The starting point.** A client shows a screenshot in which a debt of 18,400 euros is written off. The creditor says she never wrote it, and that the voice note used against her is artificial intelligence. Both are hiding something.

## 🚀 Getting started

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense WhatsApp Telegram Signal/EN"
python make_case.py
python lab01.py
```

The generator creates the `evidence/` folder with 17 files. Then run the labs in order. On some systems the command is `python3`.

> [!IMPORTANT]
> Run lab 9 before labs 12, 17 and 18: they use the backup it decrypts.

> [!WARNING]
> **Spoiler.** `make_case.py` contains the solution. Run it without reading it if you want to investigate without clues.

## 🧪 Labs

| | Program | What you practise | Chapter |
|:-:|---|---|:-:|
| 🔏 | [`lab01.py`](lab01.py) | Seal what you received and check the record | 8 |
| 📊 | [`lab02.py`](lab02.py) | Measure what each source covers | 8 |
| 🕒 | [`lab03.py`](lab03.py) | Bring four clocks into one | 8 |
| 👤 | [`lab04.py`](lab04.py) | Translate `@lid` identifiers into people | 9 |
| 💬 | [`lab05.py`](lab05.py) | Read the WhatsApp database on Android | 9 |
| 👀 | [`lab06.py`](lab06.py) | Interpret delivered and read | 10 |
| ✏️ | [`lab07.py`](lab07.py) | Recover the text from before an edit | 10 |
| 🕳️ | [`lab08.py`](lab08.py) | Find deleted messages by their gap | 10 |
| 🔐 | [`lab09.py`](lab09.py) | Decrypt a crypt15 backup with its key | 11 |
| 📜 | [`lab10.py`](lab10.py) | Read a deleted message in the `-wal` file | 12 |
| 🍏 | [`lab11.py`](lab11.py) | Detect a row added to the iPhone database | 13 |
| 🪞 | [`lab12.py`](lab12.py) | Compare both ends of the conversation | 18 |
| ✈️ | [`lab13.py`](lab13.py) | See what is missing from a Telegram export | 15 |
| ⏳ | [`lab14.py`](lab14.py) | Read expired Signal Desktop messages | 17 |
| 📄 | [`lab15.py`](lab15.py) | Test a retouched text export | 19 |
| 📸 | [`lab16.py`](lab16.py) | Examine a screenshot: file and scene | 20 |
| 🎙️ | [`lab17.py`](lab17.py) | Follow the journey of a voice note | 21 |
| 🧭 | [`lab18.py`](lab18.py) | Build the timeline | 22 |

## 📁 The case file

| Folder | Contents |
|---|---|
| `evidence/nuria/` | WhatsApp databases from an Android phone, with their `-wal`, contacts and linked devices |
| `evidence/nuria/backup/` | crypt15 backup and its key |
| `evidence/ivan/` | WhatsApp database from the iPhone, text export, screenshot and voice note |
| `evidence/elsa/` | Export of the group chat |
| `evidence/bruno/telegram/` | Telegram JSON export |
| `evidence/bruno/signal/` | Signal Desktop database, already decrypted, and an attachment |

| Support program | What it does |
|---|---|
| [`common.py`](common.py) | Reads the databases and converts their times |
| [`aesgcm.py`](aesgcm.py) | Decrypts AES-256-GCM with nothing to install. It is for teaching and slow: in a real case use a maintained tool |
| [`make_case.py`](make_case.py) | Generates the case file |

> [!NOTE]
> The case is **fictional and synthetic**. The databases imitate the structure of real ones with fewer tables and columns. Learn the method from them, and expect differences in a real case.

## 🛟 Troubleshooting

<details>
<summary><strong>I get FileNotFoundError</strong></summary>

Run `make_case.py` first and check that the terminal is in this folder. If it happens in labs 12, 17 or 18, run lab 9 first.

</details>

<details>
<summary><strong>A hash does not match the book</strong></summary>

SQLite puts random values in the `-wal` file each time it is created, so its hash and the manifest hash always change. Those of the other databases and the encrypted backup may vary with the SQLite version. The screenshot, the audio and the text files should match.

</details>

<details>
<summary><strong>The -wal file has disappeared</strong></summary>

A SQLite viewer probably merged it when it opened the database. That is exactly what chapter 12 explains. Run `make_case.py` again.

</details>

<details>
<summary><strong>Can I use them with my own phone?</strong></summary>

They are a starting point, but you will have to adapt them: the apps change their tables often. Work on a copy, and only with your own devices or with authorisation.

</details>

---

<p align="center"><a href="../README.md">⬅️ Back to the book</a> · <a href="https://github.com/RaulRenales-es/Libros">📚 All the labs</a></p>

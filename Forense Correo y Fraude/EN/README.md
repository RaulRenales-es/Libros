<p align="center"><img src="../assets/banner-en.png" alt="The Email That Cost a Million" width="100%"></p>

<p align="center">
<img alt="Python: 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-06343B?style=for-the-badge&logo=python&logoColor=white">
<img alt="Labs: 18" src="https://img.shields.io/badge/Labs-18-C0301F?style=for-the-badge">
<img alt="Dependencies: none" src="https://img.shields.io/badge/Dependencies-none-2F5259?style=for-the-badge">
<img alt="Offline: yes" src="https://img.shields.io/badge/Offline-yes-1F7A5C?style=for-the-badge">
</p>

<p align="center">
<a href="#-getting-started">🚀 Start</a> ·
<a href="#-labs">🧪 Labs</a> ·
<a href="#-the-case-file">📁 The case file</a> ·
<a href="#-troubleshooting">🛟 Help</a> ·
<a href="../ES/README.md">🇪🇸 Castellano</a>
</p>

Code for the 18 labs in the book ***The Email That Cost a Million**. Forensics of Email, Phishing and CEO Fraud, from the Headers to the Money Trail*, by Raúl Renales Agüero.

> **✉️ The starting point.** A company pays €1,003,500 in two transfers. The email passed SPF, DKIM and DMARC, the invoice was almost identical and someone called to confirm. Everyone says they did the right thing.

## 🚀 Getting started

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Correo y Fraude/EN"
python make_case.py
python lab01.py
```

The generator creates the `evidence/` folder with 22 files. Then run the labs in order. On some systems the command is `python3`.

> [!WARNING]
> **Spoiler.** `make_case.py` contains the solution. Run it without reading it if you want to investigate without clues.

> [!CAUTION]
> **Do not send money to any account in the case.** The numbers are invented, and so are their bank codes.

## 🧪 Labs

| | Program | What you practise | Chapter |
|:-:|---|---|:-:|
| 🔏 | [`lab01.py`](lab01.py) | Seal what you received | 3 |
| ✉️ | [`lab02.py`](lab02.py) | Compare the senders of each message | 3 |
| 🛣️ | [`lab03.py`](lab03.py) | Walk through the hops of an email | 5 |
| 📮 | [`lab04.py`](lab04.py) | Evaluate SPF | 6 |
| 🖋️ | [`lab05.py`](lab05.py) | Verify DKIM signatures | 6 |
| 🛂 | [`lab06.py`](lab06.py) | Check DMARC and its alignment | 6 |
| ↩️ | [`lab07.py`](lab07.py) | Undo the change made by a mailing list | 7 |
| 👯 | [`lab08.py`](lab08.py) | Look for lookalike domains | 8 |
| 🕰️ | [`lab09.py`](lab09.py) | Read the clocks and the thread | 9 |
| 🧾 | [`lab10.py`](lab10.py) | Open the layers of a PDF invoice | 10 |
| 🎣 | [`lab11.py`](lab11.py) | See where a link goes, without visiting it | 11 |
| 🚪 | [`lab12.py`](lab12.py) | Group sign-ins by session | 12 |
| 🙈 | [`lab13.py`](lab13.py) | Find out who created the mailbox rule | 13 |
| 🏦 | [`lab14.py`](lab14.py) | Validate and compare IBANs | 17 |
| ⚠️ | [`lab15.py`](lab15.py) | Read the payment file and the bank’s warning | 17 |
| 💸 | [`lab16.py`](lab16.py) | Follow the transfers and balance the total | 18 |
| ⏱️ | [`lab17.py`](lab17.py) | Calculate how much was left at each moment | 19 |
| 🕒 | [`lab18.py`](lab18.py) | Build a single timeline | 20 |

## 📁 The case file

| File or folder | Contents |
|---|---|
| `evidence/mail/` | Ten complete `.eml` messages, with headers and attachments |
| `evidence/bank/` | Payment file, verification, holders and transactions |
| `evidence/dns.json` | SPF, DKIM and DMARC records for the domains |
| `evidence/domains.json` | Registration dates of the domains |
| `evidence/browsing.csv` | Pages visited from Marta’s computer |
| `evidence/signins.csv` | Mailbox sign-ins |
| `evidence/audit.jsonl` | Actions inside the mailbox |
| `evidence/calls.csv` | Switchboard log |

| Support program | What it does |
|---|---|
| [`common.py`](common.py) | Reads the evidence in the case file |
| [`mailsig.py`](mailsig.py) | Checks DKIM signatures and SPF records |
| [`make_case.py`](make_case.py) | Generates the case file, always the same |

> [!NOTE]
> The case is **fictional and synthetic**. The DKIM signatures are really calculated and can be verified with other programs. The mailbox and bank records are simplified: expect other fields in a real case.

## 🛟 Troubleshooting

<details>
<summary><strong>I get FileNotFoundError</strong></summary>

Run `make_case.py` first and check that the terminal is in this folder.

</details>

<details>
<summary><strong>Lab 18 cannot find the time zone</strong></summary>

On Windows the time zone database may be missing. Install it with `pip install tzdata`. This is the only case where you will need to install anything.

</details>

<details>
<summary><strong>A hash does not match the book</strong></summary>

The 22 files are always generated identically within each language. Check that you have not changed the generator and that you are using the folder for the edition you are reading: the ES and EN hashes differ.

</details>

<details>
<summary><strong>Can I use them with real emails?</strong></summary>

As a starting point, yes. Always work on a copy. The DKIM keys and SPF records come from `dns.json`, not from the internet, so you will have to add those for your domains. The SPF evaluator and the PDF reader only cover what appears in the case.

</details>

## ⚖️ Use

Only examine mailboxes, computers and accounts you are authorised to examine. Reading another person’s email may be a crime, even if they work at your company.

© 2027 Raúl Renales Agüero. The code is distributed under the [repository licence](../../LICENSE). The text of the book is not covered by it. The marks mentioned belong to their owners, who took no part in this work.

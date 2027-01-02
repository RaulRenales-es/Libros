<p align="center"><img src="assets/banner-es.png" alt="Forense de criptomonedas · Cryptocurrency Forensics" width="100%"></p>

<p align="center">
<img alt="Python: 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-A8480A?style=for-the-badge&logo=python&logoColor=white">
<img alt="Labs: 18" src="https://img.shields.io/badge/Labs-18-2E1C0C?style=for-the-badge">
<img alt="Idiomas: ES + EN" src="https://img.shields.io/badge/Idiomas-ES%20%2B%20EN-75604A?style=for-the-badge">
<img alt="Dependencias: 0" src="https://img.shields.io/badge/Dependencias-0-1F7A5C?style=for-the-badge">
</p>

<h3 align="center"><a href="#-castellano">🇪🇸 Castellano</a> &nbsp;·&nbsp; <a href="#-english">🇬🇧 English</a></h3>

<table>
<tr>
<td align="center" width="50%"><a href="ES/README.md"><img src="assets/cover-es.jpg" alt="Portada en castellano" width="230"></a><br><br><strong><a href="ES/README.md">🇪🇸 Laboratorios en castellano</a></strong></td>
<td align="center" width="50%"><a href="EN/README.md"><img src="assets/cover-en.jpg" alt="English cover" width="230"></a><br><br><strong><a href="EN/README.md">🇬🇧 Labs in English</a></strong></td>
</tr>
</table>

---

## 🇪🇸 Castellano

Laboratorios del libro ***Forense de criptomonedas**. Monederos, seguimiento de transacciones y pruebas para el juzgado*, de Raúl Renales Agüero.

> La cadena dice adónde fue el dinero. No dice quién lo movió. Estos laboratorios recorren esa distancia sin inventar el camino.

### 🧭 El recorrido

```mermaid
flowchart LR
  A["🔏 Sellar<br/>y leer"] --> B["🗝️ Buscar<br/>las claves"]
  B --> C["🧭 Seguir<br/>el dinero"]
  C --> D["🏦 Preguntar<br/>al exchange"]
  D --> E["🔐 Asegurar<br/>y valorar"]
  E --> F["⚖️ Concluir"]
```

### 🪙 Qué se trabaja

| Tema y capítulos | Laboratorios |
|---|---|
| <img alt="Bitcoin: cap. 3, 5, 11, 12, 18" src="https://img.shields.io/badge/Bitcoin-cap.%203,%205,%2011,%2012,%2018-F7931A?style=for-the-badge"> | 1, 2, 3, 8, 9, 10, 16 |
| <img alt="Ethereum: cap. 4, 13" src="https://img.shields.io/badge/Ethereum-cap.%204,%2013-627EEA?style=for-the-badge"> | 11, 12 |
| <img alt="TRON: cap. 4, 14, 16" src="https://img.shields.io/badge/TRON-cap.%204,%2014,%2016-C23631?style=for-the-badge"> | 13, 14 |
| <img alt="Carteras: cap. 7, 8, 9" src="https://img.shields.io/badge/Carteras-cap.%207,%208,%209-A8480A?style=for-the-badge"> | 4, 5, 6, 7 |
| <img alt="Exchange: cap. 17" src="https://img.shields.io/badge/Exchange-cap.%2017-2E1C0C?style=for-the-badge"> | 15 |

El laboratorio 17, de valoración, y el 18, de cronología, reúnen todas las fuentes. El libro trata además Monero, las mezcladoras de contrato y las firmas que vacían cuentas, sin laboratorio propio.

### 🚀 Empezar

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Criptomonedas/ES"
python crear_caso.py
python lab01.py
```

> [!TIP]
> `ES` y `EN` contienen los mismos laboratorios. Usa una sola carpeta: los nombres de archivos y funciones cambian.

---

## 🇬🇧 English

Labs for the book ***Cryptocurrency Forensics**. Wallets, Transaction Tracing and Evidence for Court*, by Raúl Renales Agüero.

> The chain says where the money went. It does not say who moved it. These labs cover that distance without inventing the path.

### 🧭 The route

```mermaid
flowchart LR
  A["🔏 Seal<br/>and read"] --> B["🗝️ Find<br/>the keys"]
  B --> C["🧭 Follow<br/>the money"]
  C --> D["🏦 Ask the<br/>exchange"]
  D --> E["🔐 Secure<br/>and value"]
  E --> F["⚖️ Conclude"]
```

### 🪙 What is covered

| Topic and chapters | Labs |
|---|---|
| <img alt="Bitcoin: ch. 3, 5, 11, 12, 18" src="https://img.shields.io/badge/Bitcoin-ch.%203,%205,%2011,%2012,%2018-F7931A?style=for-the-badge"> | 1, 2, 3, 8, 9, 10, 16 |
| <img alt="Ethereum: ch. 4, 13" src="https://img.shields.io/badge/Ethereum-ch.%204,%2013-627EEA?style=for-the-badge"> | 11, 12 |
| <img alt="TRON: ch. 4, 14, 16" src="https://img.shields.io/badge/TRON-ch.%204,%2014,%2016-C23631?style=for-the-badge"> | 13, 14 |
| <img alt="Wallets: ch. 7, 8, 9" src="https://img.shields.io/badge/Wallets-ch.%207,%208,%209-A8480A?style=for-the-badge"> | 4, 5, 6, 7 |
| <img alt="Exchange: ch. 17" src="https://img.shields.io/badge/Exchange-ch.%2017-2E1C0C?style=for-the-badge"> | 15 |

Lab 17, on valuation, and lab 18, on the timeline, bring the sources together. The book also covers Monero, contract mixers and signatures that empty accounts, without a lab of their own.

### 🚀 Getting started

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Criptomonedas/EN"
python make_case.py
python lab01.py
```

> [!TIP]
> `ES` and `EN` contain the same labs. Use only one folder: file and function names change.

---

> [!IMPORTANT]
> El caso es ficticio y los datos son sintéticos. No envíes dinero a sus direcciones ni uses sus frases semilla.
> The case is fictional and the data are synthetic. Do not send money to its addresses or use its seed phrases.

© 2027 Raúl Renales Agüero · [Licencia del repositorio / Repository licence](../LICENSE)

<p align="center"><img src="assets/banner-es.png" alt="El correo que costó un millón · The Email That Cost a Million" width="100%"></p>

<p align="center">
<img alt="Python: 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-06343B?style=for-the-badge&logo=python&logoColor=white">
<img alt="Labs: 18" src="https://img.shields.io/badge/Labs-18-C0301F?style=for-the-badge">
<img alt="Idiomas: ES + EN" src="https://img.shields.io/badge/Idiomas-ES%20%2B%20EN-2F5259?style=for-the-badge">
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

Laboratorios del libro ***El correo que costó un millón**. Forense de correo, phishing y fraude del CEO, desde las cabeceras hasta el rastro del dinero*, de Raúl Renales Agüero.

> Un correo puede superar todas las comprobaciones y ser falso. Estos laboratorios enseñan qué demuestra cada una y qué deja sin demostrar.

### 🧭 El recorrido

```mermaid
flowchart LR
  A["✉️ Leer<br/>el mensaje"] --> B["🖋️ Comprobar<br/>las firmas"]
  B --> C["🚪 Entrar<br/>en el buzón"]
  C --> D["🏦 Revisar<br/>los pagos"]
  D --> E["💸 Seguir<br/>el dinero"]
  E --> F["🕒 Ordenar<br/>los hechos"]
```

### ✉️ Qué se trabaja

| Tema y capítulos | Laboratorios |
|---|---|
| <img alt="Mensaje: cap. 3, 5, 9" src="https://img.shields.io/badge/Mensaje-cap.%203%2C%205%2C%209-06343B?style=for-the-badge"> | 1, 2, 3, 9 |
| <img alt="SPF, DKIM y DMARC: cap. 6, 7" src="https://img.shields.io/badge/SPF,%20DKIM%20y%20DMARC-cap.%206%2C%207-2F6F78?style=for-the-badge"> | 4, 5, 6, 7 |
| <img alt="Dominios y facturas: cap. 8, 10" src="https://img.shields.io/badge/Dominios%20y%20facturas-cap.%208%2C%2010-2F5259?style=for-the-badge"> | 8, 10 |
| <img alt="Buzón: cap. 11, 12, 13" src="https://img.shields.io/badge/Buzón-cap.%2011%2C%2012%2C%2013-8A5A00?style=for-the-badge"> | 11, 12, 13 |
| <img alt="Dinero: cap. 17, 18, 19" src="https://img.shields.io/badge/Dinero-cap.%2017%2C%2018%2C%2019-C0301F?style=for-the-badge"> | 14, 15, 16, 17 |

El laboratorio 18, de cronología, reúne todas las fuentes. El libro trata además la primera hora, quién responde de la pérdida, el informe y la prevención, sin laboratorio propio.

### 🚀 Empezar

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Correo y Fraude/ES"
python crear_caso.py
python lab01.py
```

> [!TIP]
> `ES` y `EN` contienen los mismos laboratorios. Usa una sola carpeta: los nombres de archivos y funciones cambian.

---

## 🇬🇧 English

Labs for the book ***The Email That Cost a Million**. Forensics of Email, Phishing and CEO Fraud, from the Headers to the Money Trail*, by Raúl Renales Agüero.

> An email can pass every check and still be false. These labs show what each check proves and what it leaves unproved.

### 🧭 The route

```mermaid
flowchart LR
  A["✉️ Read the<br/>message"] --> B["🖋️ Check the<br/>signatures"]
  B --> C["🚪 Look inside<br/>the mailbox"]
  C --> D["🏦 Review the<br/>payments"]
  D --> E["💸 Follow<br/>the money"]
  E --> F["🕒 Order<br/>the facts"]
```

### ✉️ What is covered

| Topic and chapters | Labs |
|---|---|
| <img alt="Message: ch. 3, 5, 9" src="https://img.shields.io/badge/Message-ch.%203%2C%205%2C%209-06343B?style=for-the-badge"> | 1, 2, 3, 9 |
| <img alt="SPF, DKIM and DMARC: ch. 6, 7" src="https://img.shields.io/badge/SPF,%20DKIM%20and%20DMARC-ch.%206%2C%207-2F6F78?style=for-the-badge"> | 4, 5, 6, 7 |
| <img alt="Domains and invoices: ch. 8, 10" src="https://img.shields.io/badge/Domains%20and%20invoices-ch.%208%2C%2010-2F5259?style=for-the-badge"> | 8, 10 |
| <img alt="Mailbox: ch. 11, 12, 13" src="https://img.shields.io/badge/Mailbox-ch.%2011%2C%2012%2C%2013-8A5A00?style=for-the-badge"> | 11, 12, 13 |
| <img alt="Money: ch. 17, 18, 19" src="https://img.shields.io/badge/Money-ch.%2017%2C%2018%2C%2019-C0301F?style=for-the-badge"> | 14, 15, 16, 17 |

Lab 18, on the timeline, brings all the sources together. The book also covers the first hour, who bears the loss, the report and prevention, without a lab of their own.

### 🚀 Getting started

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Correo y Fraude/EN"
python make_case.py
python lab01.py
```

> [!TIP]
> `ES` and `EN` contain the same labs. Use only one folder: file and function names change.

---

> [!IMPORTANT]
> El caso es ficticio y los datos son sintéticos. No envíes dinero a sus cuentas.
> The case is fictional and the data are synthetic. Do not send money to its accounts.

© 2027 Raúl Renales Agüero · [Licencia del repositorio / Repository licence](../LICENSE)

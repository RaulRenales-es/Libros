<p align="center"><img src="assets/banner-es.png" alt="WhatsApp, Telegram y Signal como prueba" width="100%"></p>

<p align="center">
<img alt="Python: 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-C2410C?style=for-the-badge&logo=python&logoColor=white">
<img alt="Laboratorios: 18" src="https://img.shields.io/badge/Laboratorios-18-3B1710?style=for-the-badge">
<img alt="Idiomas: ES | EN" src="https://img.shields.io/badge/Idiomas-ES%20|%20EN-7A5A4C?style=for-the-badge">
<img alt="Dependencias: ninguna" src="https://img.shields.io/badge/Dependencias-ninguna-1F7A5C?style=for-the-badge">
</p>

<h3 align="center"><a href="ES/README.md">🇪🇸 Laboratorios en castellano</a> &nbsp;·&nbsp; <a href="EN/README.md">🇬🇧 Labs in English</a></h3>

<table>
<tr>
<td width="220"><img src="assets/cover-es.jpg" alt="Portada en castellano" width="200"></td>
<td>

Laboratorios del libro ***WhatsApp, Telegram y Signal como prueba**. Guía forense de chats, audios, copias de seguridad y capturas manipuladas*, de Raúl Renales Agüero.

**Qué vas a poder hacer:**

- 🪞 comparar las dos copias de una conversación;
- 🔐 abrir una copia de seguridad cifrada con su clave;
- 📜 leer un mensaje «eliminado para todos»;
- 🍏 descubrir una fila añadida en la base de un iPhone;
- 📸 encontrar lo imposible en una captura;
- 🎙️ seguir una nota de voz hasta la cuenta que la envió.

</td>
</tr>
</table>

## 🧭 Cómo encajan las piezas

```mermaid
flowchart LR
    N["📱 Android de Nuria"] --> E{{"🪞 ¿Está en las dos puntas?"}}
    C["🔐 Copia crypt15"] --> N
    I["🍏 Copia del iPhone de Iván"] --> E
    X["📄 Exportación, captura y audio"] --> I
    G["👥 Grupo, Telegram y Signal"] --> E
    E --> T["🧭 Cronología e informe"]
```

## 📱 Laboratorios por aplicación

| Aplicación | Laboratorios |
|---|---|
| <img alt="WhatsApp Android: labs" src="https://img.shields.io/badge/WhatsApp%20Android-labs-25D366?style=for-the-badge"> | 5, 6, 7, 8, 9, 10 |
| <img alt="WhatsApp iPhone: labs" src="https://img.shields.io/badge/WhatsApp%20iPhone-labs-128C7E?style=for-the-badge"> | 11, 12 |
| <img alt="Telegram: labs" src="https://img.shields.io/badge/Telegram-labs-26A5E4?style=for-the-badge"> | 13 |
| <img alt="Signal: labs" src="https://img.shields.io/badge/Signal-labs-3A76F0?style=for-the-badge"> | 14 |

Los demás sirven para cualquier aplicación: sellar, medir, comparar y ordenar.

## 🚀 Empezar

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense WhatsApp Telegram Signal/ES"
python crear_caso.py
python lab01.py
```

> [!TIP]
> `ES` y `EN` contienen los mismos laboratorios. Usa solo una carpeta: cambian los nombres de archivos y funciones.

---

## 🌍 English

<table>
<tr>
<td width="220"><img src="assets/cover-en.jpg" alt="English cover" width="200"></td>
<td>

Labs for the book ***WhatsApp, Telegram and Signal as Evidence**. A Forensic Guide to Chats, Voice Notes, Backups and Doctored Screenshots*, by Raúl Renales Agüero.

Compare both copies of a conversation, open an encrypted backup with its key, read a message "deleted for everyone", find a row added to an iPhone database, test a screenshot and trace a voice note to the account that sent it.

**[🇬🇧 Go to the labs](EN/README.md)**

</td>
</tr>
</table>

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense WhatsApp Telegram Signal/EN"
python make_case.py
python lab01.py
```

> [!TIP]
> `ES` and `EN` contain the same labs. Use only one folder: file and function names change.

---

> [!IMPORTANT]
> El caso es ficticio y los datos son sintéticos. Examina solo teléfonos y cuentas para los que tengas autorización.
> The case is fictional and the data are synthetic. Only examine phones and accounts you are authorised to examine.

© 2027 Raúl Renales Agüero · [Licencia del repositorio / Repository licence](../LICENSE)

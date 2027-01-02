<div align="center">

# 📚 Laboratorios de los libros de Raúl Renales Agüero

**Scripts, evidencias y soluciones para practicar informática forense, respuesta a incidentes y seguridad de la IA.**

[![Libros](https://img.shields.io/badge/Libros-10-8A2BE2)](#-libros-y-laboratorios)
[![Laboratorios](https://img.shields.io/badge/Laboratorios-174-2EA44F)](#-libros-y-laboratorios)
[![Disciplina](https://img.shields.io/badge/Disciplina-DFIR-0A66C2)](#-libros-y-laboratorios)
[![Idiomas](https://img.shields.io/badge/Idiomas-ES%20%7C%20EN-E4572E)](#-english)
[![Licencia](https://img.shields.io/badge/Licencia-GPL--3.0-blue?logo=gnu&logoColor=white)](LICENSE)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Bash](https://img.shields.io/badge/Bash-scripts-4EAA25?logo=gnubash&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-forense-FCC624?logo=linux&logoColor=black)
![Último cambio](https://img.shields.io/github/last-commit/RaulRenales-es/Libros?label=%C3%9Altimo%20cambio&color=informational)

[📖 Libros](#-libros-y-laboratorios) ·
[🚀 Empezar](#-empezar) ·
[🧰 Requisitos](#-requisitos) ·
[🐛 Erratas](#-erratas-y-sugerencias) ·
[🌍 English](#-english)

</div>

---

Aquí están los materiales prácticos que acompañan a mis libros para Amazon y Google Play Libros. Con ellos puedes repetir cada ejercicio en tu equipo, comprobar los resultados y adaptar el código a tus propias pruebas.

> [!NOTE]
> Este repositorio complementa los libros, no los sustituye. Las explicaciones y el contexto de cada caso están en la obra correspondiente.

## 📖 Libros y laboratorios

Elige tu libro y entra en su carpeta. Cada una tiene un `README` con el índice y las instrucciones.

| | Libro | Caso | Qué incluye | Idioma | Carpeta |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 🪟 | [**Forense Windows a fondo**](TintaRoja/) | Tinta Roja | 25 laboratorios con soluciones | ES | [`TintaRoja`](TintaRoja/) |
| ☁️ | [**Forense Microsoft 365 y Entra ID a fondo**](Azahar/) | Azahar | 25 laboratorios con soluciones | ES | [`Azahar`](Azahar/) |
| 🐧 | [**Forense Linux a fondo**](Pegaso/) | Pegaso | 25 laboratorios con soluciones | ES | [`Pegaso`](Pegaso/) |
| 🤖 | [**Forense de agentes y sistemas de IA**](Forense%20Agentes%20IA/) | Aldaba | 13 laboratorios en Python | ES · EN | [`Forense Agentes IA`](Forense%20Agentes%20IA/) |
| 🧠 | [**Forense de memoria RAM**](Forense%20Memoria%20RAM/) | Salitre | 16 laboratorios: 15 en Python y 1 con Volatility 3 | ES · EN | [`Forense Memoria RAM`](Forense%20Memoria%20RAM/) |
| 💬 | [**La IA como prueba**](Forense%20Plataformas%20IA/) | Celosía | 16 laboratorios en Python: ChatGPT, Claude, Copilot, Gemini y otras | ES · EN | [`Forense Plataformas IA`](Forense%20Plataformas%20IA/) |
| 📲 | [**WhatsApp, Telegram y Signal como prueba**](Forense%20WhatsApp%20Telegram%20Signal/) | Azogue | 18 laboratorios en Python: chats, copias cifradas, capturas y notas de voz | ES · EN | [`Forense WhatsApp Telegram Signal`](Forense%20WhatsApp%20Telegram%20Signal/) |
| 🪙 | [**Forense de criptomonedas**](Forense%20Criptomonedas/) | Noria | 18 laboratorios en Python: Bitcoin, Ethereum, TRON y carteras | ES · EN | [`Forense Criptomonedas`](Forense%20Criptomonedas/) |
| ✉️ | [**El correo que costó un millón**](Forense%20Correo%20y%20Fraude/) | Lacre | 18 laboratorios en Python: cabeceras, phishing, buzón y transferencias | ES · EN | [`Forense Correo y Fraude`](Forense%20Correo%20y%20Fraude/) |
| 🧪 | [**Forense Linux**](Forense-Linux/) | | 3 scripts de Bash: adquisición, triaje y línea temporal | ES | [`Forense-Linux`](Forense-Linux/) |

🛒 **¿Buscas los libros?** [Consulta todos los títulos](https://goo.su/O9beOza).

## 🚀 Empezar

### 1. Descarga los materiales

```bash
git clone --depth 1 https://github.com/RaulRenales-es/Libros.git
cd Libros
```

Si no usas Git, pulsa **Code → Download ZIP** en la parte superior de esta página. En Tinta Roja, Azahar y Pegaso también puedes descargar cada laboratorio por separado.

### 2. Abre el primer laboratorio

<details>
<summary>📦 <b>Libros con laboratorios en ZIP</b>: Tinta Roja, Azahar y Pegaso</summary>

<br>

Descomprime el laboratorio y empieza por `LEEME.txt`, que contiene el enunciado. Por ejemplo, en Linux:

```bash
cd TintaRoja
unzip lab-01.zip
cd lab-01
sha256sum -c SHA256SUMS.txt
cat LEEME.txt
```

En Pegaso, los hashes están en `MANIFIESTO.txt`. En Windows, calcula los hashes con `Get-FileHash` y compáralos.

</details>

<details>
<summary>🐍 <b>Libros con laboratorios en Python</b>: agentes de IA, memoria RAM, plataformas de IA, mensajería, criptomonedas y correo</summary>

<br>

Entra en la carpeta de tu idioma, genera el caso y ejecuta el primer laboratorio:

```bash
cd "Forense Agentes IA/ES"
python crear_caso.py
python lab01.py
```

Para los otros libros, cambia la carpeta por `Forense Memoria RAM/ES`, `Forense Plataformas IA/ES`, `Forense WhatsApp Telegram Signal/ES`, `Forense Criptomonedas/ES` o `Forense Correo y Fraude/ES`. En algunos sistemas, el comando es `python3`.

`crear_caso.py` contiene la solución: ejecútalo sin leerlo si quieres investigar sin pistas.

</details>

<details>
<summary>🖥️ <b>Scripts de Bash</b>: Forense Linux</summary>

<br>

Consulta primero las opciones y las advertencias en el [README de la carpeta](Forense-Linux/readme.md):

```bash
cd Forense-Linux
bash acquire_disk_memory.sh --help
```

Estos scripts trabajan sobre el sistema real y suelen necesitar permisos de administrador. Pruébalos antes en una máquina virtual.

</details>

### 3. Investiga antes de mirar la solución

Verifica los archivos, escribe tus conclusiones y después compáralas con la solución. Lo importante es poder justificar cada respuesta con una evidencia.

## 🧰 Requisitos

| Material | Qué necesitas |
| :--- | :--- |
| 📦 Laboratorios en ZIP | Windows o Linux, un editor de texto y un visor de CSV |
| 🐍 Laboratorios en Python | Python 3.10 o posterior, sin más dependencias |
| 🧠 Laboratorio 16 de memoria RAM | Además, Volatility 3. [Ver instrucciones](Forense%20Memoria%20RAM/LINUX/README.md) |
| 🖥️ Scripts de Bash | Linux y, en general, permisos de administrador |

Algunos libros recomiendan herramientas adicionales. Las encontrarás en el `README` de su carpeta.

## 🔐 Uso responsable

> [!WARNING]
> Aplica estas técnicas solo a sistemas y datos propios, o con autorización expresa de su titular.

Los casos son ficticios: las empresas y las personas que aparecen en ellos son inventadas. El material tiene fines formativos.

## 🐛 Erratas y sugerencias

¿Algo no funciona o no coincide con el libro? [Abre una incidencia](https://github.com/RaulRenales-es/Libros/issues/new) e indica:

- 📕 el libro y el número de laboratorio;
- 📄 el archivo afectado;
- 💻 tu sistema operativo y el mensaje de error, si lo hay.

Las correcciones se publican aquí. Para recibirlas en tu copia, ejecuta `git pull`.

## 🌍 English

Hands-on labs for the books by Raúl Renales Agüero on digital forensics, incident response and AI security. Six books are available in English:

| | Book | Labs | Folder |
| :---: | :--- | :--- | :--- |
| 🤖 | [**AI Agent and System Forensics**](Forense%20Agentes%20IA/EN/) | 13 Python labs | [`Forense Agentes IA/EN`](Forense%20Agentes%20IA/EN/) |
| 🧠 | [**RAM Forensics**](Forense%20Memoria%20RAM/EN/) | 15 Python labs and 1 with Volatility 3 | [`Forense Memoria RAM/EN`](Forense%20Memoria%20RAM/EN/) |
| 💬 | [**AI as Evidence**](Forense%20Plataformas%20IA/EN/) | 16 Python labs: ChatGPT, Claude, Copilot, Gemini and others | [`Forense Plataformas IA/EN`](Forense%20Plataformas%20IA/EN/) |
| 📲 | [**WhatsApp, Telegram and Signal as Evidence**](Forense%20WhatsApp%20Telegram%20Signal/EN/) | 18 Python labs: chats, encrypted backups, screenshots and voice notes | [`Forense WhatsApp Telegram Signal/EN`](Forense%20WhatsApp%20Telegram%20Signal/EN/) |
| 🪙 | [**Cryptocurrency Forensics**](Forense%20Criptomonedas/EN/) | 18 Python labs: Bitcoin, Ethereum, TRON and wallets | [`Forense Criptomonedas/EN`](Forense%20Criptomonedas/EN/) |
| ✉️ | [**The Email That Cost a Million**](Forense%20Correo%20y%20Fraude/EN/) | 18 Python labs: headers, phishing, mailbox and transfers | [`Forense Correo y Fraude/EN`](Forense%20Correo%20y%20Fraude/EN/) |

You need Python 3.10 or later. Run `make_case.py` first, then `lab01.py`. Only use these techniques on systems and data you are authorised to examine.

## 👤 Autor

**Raúl Renales Agüero**, profesional de la ciberseguridad especializado en informática forense, respuesta a incidentes, operaciones de seguridad y formación.

[![GitHub](https://img.shields.io/badge/GitHub-RaulRenales--es-181717?logo=github&logoColor=white)](https://github.com/RaulRenales-es)
[![Libros](https://img.shields.io/badge/Libros-Ver%20todos-FF9900)](https://goo.su/O9beOza)

## 📜 Licencia

Este repositorio se distribuye con la licencia [GPL-3.0](LICENSE). El texto de los libros no forma parte de él y conserva todos sus derechos.

---

<div align="center">

⭐ **Si estos laboratorios te ayudan, deja una estrella para que otros lectores los encuentren.**

</div>

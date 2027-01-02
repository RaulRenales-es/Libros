<p align="center"><img src="../assets/banner-es.png" alt="WhatsApp, Telegram y Signal como prueba" width="100%"></p>

<p align="center">
<img alt="Python: 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-C2410C?style=for-the-badge&logo=python&logoColor=white">
<img alt="Laboratorios: 18" src="https://img.shields.io/badge/Laboratorios-18-3B1710?style=for-the-badge">
<img alt="Dependencias: ninguna" src="https://img.shields.io/badge/Dependencias-ninguna-7A5A4C?style=for-the-badge">
<img alt="Sin conexión: sí" src="https://img.shields.io/badge/Sin%20conexión-sí-1F7A5C?style=for-the-badge">
</p>

<p align="center">
<a href="#-puesta-en-marcha">🚀 Empezar</a> ·
<a href="#-laboratorios">🧪 Laboratorios</a> ·
<a href="#-el-expediente">📁 El expediente</a> ·
<a href="#-problemas-frecuentes">🛟 Ayuda</a> ·
<a href="../EN/README.md">🇬🇧 English</a>
</p>

Código de los 18 laboratorios del libro ***WhatsApp, Telegram y Signal como prueba**. Guía forense de chats, audios, copias de seguridad y capturas manipuladas*, de Raúl Renales Agüero.

> **📸 El punto de partida.** Un cliente enseña una captura en la que le perdonan una deuda de 18.400 euros. La acreedora dice que nunca lo escribió y que la nota de voz que la compromete es inteligencia artificial. Los dos ocultan algo.

## 🚀 Puesta en marcha

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense WhatsApp Telegram Signal/ES"
python crear_caso.py
python lab01.py
```

El generador crea la carpeta `evidencia/` con 17 archivos. Después, ejecuta los laboratorios en orden. En algunos sistemas el comando es `python3`.

> [!IMPORTANT]
> Ejecuta el laboratorio 9 antes que el 12, el 17 y el 18: usan la copia que descifra.

> [!WARNING]
> **Spoiler.** `crear_caso.py` contiene la solución. Ejecútalo sin leerlo si quieres investigar sin pistas.

## 🧪 Laboratorios

| | Programa | Qué practicas | Capítulo |
|:-:|---|---|:-:|
| 🔏 | [`lab01.py`](lab01.py) | Sellar lo recibido y revisar el acta | 8 |
| 📊 | [`lab02.py`](lab02.py) | Medir qué cubre cada fuente | 8 |
| 🕒 | [`lab03.py`](lab03.py) | Llevar cuatro relojes a uno solo | 8 |
| 👤 | [`lab04.py`](lab04.py) | Traducir identificadores `@lid` a personas | 9 |
| 💬 | [`lab05.py`](lab05.py) | Leer la base de WhatsApp en Android | 9 |
| 👀 | [`lab06.py`](lab06.py) | Interpretar entregado y leído | 10 |
| ✏️ | [`lab07.py`](lab07.py) | Recuperar el texto anterior a una edición | 10 |
| 🕳️ | [`lab08.py`](lab08.py) | Encontrar mensajes borrados por su hueco | 10 |
| 🔐 | [`lab09.py`](lab09.py) | Descifrar una copia crypt15 con su clave | 11 |
| 📜 | [`lab10.py`](lab10.py) | Leer un mensaje borrado en el archivo `-wal` | 12 |
| 🍏 | [`lab11.py`](lab11.py) | Detectar una fila añadida en la base del iPhone | 13 |
| 🪞 | [`lab12.py`](lab12.py) | Comparar las dos puntas de la conversación | 18 |
| ✈️ | [`lab13.py`](lab13.py) | Ver qué falta en una exportación de Telegram | 15 |
| ⏳ | [`lab14.py`](lab14.py) | Leer mensajes caducados de Signal Desktop | 17 |
| 📄 | [`lab15.py`](lab15.py) | Contrastar una exportación de texto retocada | 19 |
| 📸 | [`lab16.py`](lab16.py) | Examinar una captura: archivo y escena | 20 |
| 🎙️ | [`lab17.py`](lab17.py) | Seguir el recorrido de una nota de voz | 21 |
| 🧭 | [`lab18.py`](lab18.py) | Construir la cronología | 22 |

## 📁 El expediente

| Carpeta | Contenido |
|---|---|
| `evidencia/nuria/` | Bases de WhatsApp de un Android, con su `-wal`, contactos y dispositivos vinculados |
| `evidencia/nuria/copia/` | Copia de seguridad crypt15 y su clave |
| `evidencia/ivan/` | Base de WhatsApp del iPhone, exportación de texto, captura y nota de voz |
| `evidencia/elsa/` | Exportación del grupo |
| `evidencia/bruno/telegram/` | Exportación JSON de Telegram |
| `evidencia/bruno/signal/` | Base de Signal Desktop, ya descifrada, y un adjunto |

| Programa de apoyo | Para qué sirve |
|---|---|
| [`comun.py`](comun.py) | Lee las bases y convierte sus horas |
| [`aesgcm.py`](aesgcm.py) | Descifra AES-256-GCM sin instalar nada. Es didáctico y lento: en un caso real usa una herramienta mantenida |
| [`crear_caso.py`](crear_caso.py) | Genera el expediente |

> [!NOTE]
> El caso es **ficticio y sintético**. Las bases imitan la estructura de las reales con menos tablas y columnas. Aprende con ellas el método y espera diferencias en un caso real.

## 🛟 Problemas frecuentes

<details>
<summary><strong>Aparece FileNotFoundError</strong></summary>

Ejecuta antes `crear_caso.py` y comprueba que la terminal está en esta carpeta. Si ocurre en los laboratorios 12, 17 o 18, ejecuta antes el 9.

</details>

<details>
<summary><strong>Un hash no coincide con el del libro</strong></summary>

SQLite pone valores aleatorios en el archivo `-wal` cada vez que se crea, así que su hash y el del manifiesto cambian siempre. Los de las demás bases y la copia cifrada pueden variar con la versión de SQLite. La captura, el audio y los archivos de texto deben coincidir.

</details>

<details>
<summary><strong>El archivo -wal ha desaparecido</strong></summary>

Lo habrá volcado un visor de SQLite al abrir la base. Es justo lo que explica el capítulo 12. Vuelve a ejecutar `crear_caso.py`.

</details>

<details>
<summary><strong>¿Puedo usarlos con mi propio móvil?</strong></summary>

Sirven como punto de partida, pero habrá que adaptarlos: las aplicaciones cambian sus tablas a menudo. Trabaja sobre una copia y solo con dispositivos propios o con autorización.

</details>

---

<p align="center"><a href="../README.md">⬅️ Volver al libro</a> · <a href="https://github.com/RaulRenales-es/Libros">📚 Todos los laboratorios</a></p>

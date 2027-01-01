<p align="center"><img src="../assets/banner-es.png" alt="La IA como prueba" width="100%"></p>

<p align="center">
<img alt="Python: 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-B4235A?style=for-the-badge&logo=python&logoColor=white">
<img alt="Laboratorios: 16" src="https://img.shields.io/badge/Laboratorios-16-2A1038?style=for-the-badge">
<img alt="Dependencias: ninguna" src="https://img.shields.io/badge/Dependencias-ninguna-5A4565?style=for-the-badge">
<img alt="Sin conexión: sí" src="https://img.shields.io/badge/Sin%20conexión-sí-1F7A5C?style=for-the-badge">
</p>

<p align="center">
<a href="#-puesta-en-marcha">🚀 Empezar</a> ·
<a href="#-laboratorios">🧪 Laboratorios</a> ·
<a href="#-el-expediente">📁 El expediente</a> ·
<a href="#-problemas-frecuentes">🛟 Ayuda</a> ·
<a href="../EN/README.md">🇬🇧 English</a>
</p>

Código de los 16 laboratorios del libro ***La IA como prueba**. Guía forense de ChatGPT, Claude, Copilot, Gemini y otras plataformas*, de Raúl Renales Agüero.

> **📸 El punto de partida.** Un correo anónimo trae la captura de una conversación con ChatGPT. Parece condenar a una empleada. Ella dice que es falsa. Un compañero dice que él ni usa ChatGPT. Ninguno cuenta toda la verdad.

## 🚀 Puesta en marcha

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Plataformas IA/ES"
python crear_caso.py
python lab01.py
```

El generador crea la carpeta `evidencia/` con 24 archivos. Después, ejecuta los laboratorios en orden. En algunos sistemas el comando es `python3`.

> [!WARNING]
> **Spoiler.** `crear_caso.py` contiene la solución. Ejecútalo sin leerlo si quieres investigar sin pistas.

## 🧪 Laboratorios

| | Programa | Qué practicas | Capítulo |
|:-:|---|---|:-:|
| 🔏 | [`lab01.py`](lab01.py) | Sellar lo recibido y comprobar el inventario | 6 |
| 📊 | [`lab02.py`](lab02.py) | Medir qué cubre cada fuente | 8 |
| 🕒 | [`lab03.py`](lab03.py) | Llevar cinco relojes a uno solo | 8 |
| 🌳 | [`lab04.py`](lab04.py) | Ver las ramas ocultas de una conversación | 9 |
| 👻 | [`lab05.py`](lab05.py) | Sacar mensajes ocultos y adjuntos | 9 |
| 🗑️ | [`lab06.py`](lab06.py) | Documentar una conversación borrada | 10 |
| 🧩 | [`lab07.py`](lab07.py) | Unir la auditoría con el contenido | 11 |
| 🧵 | [`lab08.py`](lab08.py) | Recomponer los hilos de Mi actividad | 12 |
| 🌐 | [`lab09.py`](lab09.py) | Comparar dos historiales del navegador | 14 |
| 🔌 | [`lab10.py`](lab10.py) | Saber qué extensión podía leer los chats | 15 |
| 📱 | [`lab11.py`](lab11.py) | Encontrar conversaciones huérfanas en un móvil | 17 |
| 🔑 | [`lab12.py`](lab12.py) | Cruzar sesiones y direcciones IP | 19 |
| 📸 | [`lab13.py`](lab13.py) | Contrastar una captura de pantalla | 20 |
| 📝 | [`lab14.py`](lab14.py) | Comparar dos textos con un control | 21 |
| 🖼️ | [`lab15.py`](lab15.py) | Buscar credenciales C2PA en una imagen | 21 |
| 🧭 | [`lab16.py`](lab16.py) | Construir la cronología | 22 |

## 📁 El expediente

| Carpeta | Contenido |
|---|---|
| `evidencia/chatgpt/` | Exportación de una cuenta personal |
| `evidencia/gemini/` | Registro de Mi actividad |
| `evidencia/claude/` | Auditoría, lista de chats y exportación de empresa |
| `evidencia/copilot/` | Auditoría y búsqueda de contenido |
| `evidencia/navegador/` | Historial de dos portátiles y extensiones |
| `evidencia/movil/` | Base de datos de una aplicación de IA |
| `evidencia/proveedor/` | Sesiones de la cuenta |
| `evidencia/captura/` | Transcripción de la imagen anónima |
| `evidencia/ofertas/` | Ofertas presentadas e imágenes |

| Programa de apoyo | Para qué sirve |
|---|---|
| [`comun.py`](comun.py) | Lee los formatos del caso y convierte sus horas |
| [`crear_caso.py`](crear_caso.py) | Genera el expediente, siempre igual |

> [!NOTE]
> El caso es **ficticio y sintético**. Los archivos imitan la estructura de los reales con menos campos, y el registro del proveedor usa un formato inventado. Aprende con ellos el método y espera diferencias en un caso real.

## 🛟 Problemas frecuentes

<details>
<summary><strong>Aparece FileNotFoundError</strong></summary>

Ejecuta antes `crear_caso.py` y comprueba que la terminal está en esta carpeta.

</details>

<details>
<summary><strong>Un hash no coincide con el del libro</strong></summary>

Los tres archivos SQLite guardan en su cabecera la versión de la biblioteca, así que pueden dar otro hash en tu equipo, y el del manifiesto cambiará con ellos. Los demás archivos deben coincidir.

</details>

<details>
<summary><strong>¿Puedo usarlos con mi propia exportación?</strong></summary>

Sirven como punto de partida, pero habrá que adaptarlos: las plataformas cambian sus formatos. Trabaja sobre una copia y solo con cuentas propias o con autorización.

</details>

## ⚖️ Uso

Accede solo a cuentas, dispositivos y datos para los que tengas autorización.

© 2027 Raúl Renales Agüero. El código se distribuye con la [licencia del repositorio](../../LICENSE). El texto del libro no está incluido en ella. Las marcas citadas pertenecen a sus titulares, que no han participado en esta obra.

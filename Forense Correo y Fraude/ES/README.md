<p align="center"><img src="../assets/banner-es.png" alt="El correo que costó un millón" width="100%"></p>

<p align="center">
<img alt="Python: 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-06343B?style=for-the-badge&logo=python&logoColor=white">
<img alt="Laboratorios: 18" src="https://img.shields.io/badge/Laboratorios-18-C0301F?style=for-the-badge">
<img alt="Dependencias: ninguna" src="https://img.shields.io/badge/Dependencias-ninguna-2F5259?style=for-the-badge">
<img alt="Sin conexión: sí" src="https://img.shields.io/badge/Sin%20conexión-sí-1F7A5C?style=for-the-badge">
</p>

<p align="center">
<a href="#-puesta-en-marcha">🚀 Empezar</a> ·
<a href="#-laboratorios">🧪 Laboratorios</a> ·
<a href="#-el-expediente">📁 El expediente</a> ·
<a href="#-problemas-frecuentes">🛟 Ayuda</a> ·
<a href="../EN/README.md">🇬🇧 English</a>
</p>

Código de los 18 laboratorios del libro ***El correo que costó un millón**. Forense de correo, phishing y fraude del CEO, desde las cabeceras hasta el rastro del dinero*, de Raúl Renales Agüero.

> **✉️ El punto de partida.** Una empresa paga 1.003.500 € en dos transferencias. El correo pasó SPF, DKIM y DMARC, la factura era casi idéntica y alguien llamó para confirmar. Todos dicen haber hecho lo correcto.

## 🚀 Puesta en marcha

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Correo y Fraude/ES"
python crear_caso.py
python lab01.py
```

El generador crea la carpeta `evidencia/` con 22 archivos. Después, ejecuta los laboratorios en orden. En algunos sistemas el comando es `python3`.

> [!WARNING]
> **Spoiler.** `crear_caso.py` contiene la solución. Ejecútalo sin leerlo si quieres investigar sin pistas.

> [!CAUTION]
> **No envíes dinero a ninguna cuenta del caso.** Los números son inventados y su código de entidad también.

## 🧪 Laboratorios

| | Programa | Qué practicas | Capítulo |
|:-:|---|---|:-:|
| 🔏 | [`lab01.py`](lab01.py) | Sellar lo recibido | 3 |
| ✉️ | [`lab02.py`](lab02.py) | Comparar los remitentes de cada mensaje | 3 |
| 🛣️ | [`lab03.py`](lab03.py) | Recorrer los saltos de un correo | 5 |
| 📮 | [`lab04.py`](lab04.py) | Evaluar SPF | 6 |
| 🖋️ | [`lab05.py`](lab05.py) | Verificar firmas DKIM | 6 |
| 🛂 | [`lab06.py`](lab06.py) | Comprobar DMARC y su alineación | 6 |
| ↩️ | [`lab07.py`](lab07.py) | Deshacer el cambio de una lista de correo | 7 |
| 👯 | [`lab08.py`](lab08.py) | Buscar dominios parecidos | 8 |
| 🕰️ | [`lab09.py`](lab09.py) | Leer los relojes y el hilo | 9 |
| 🧾 | [`lab10.py`](lab10.py) | Abrir las capas de una factura PDF | 10 |
| 🎣 | [`lab11.py`](lab11.py) | Ver adónde lleva un enlace, sin visitarlo | 11 |
| 🚪 | [`lab12.py`](lab12.py) | Agrupar los accesos por sesión | 12 |
| 🙈 | [`lab13.py`](lab13.py) | Averiguar quién creó la regla del buzón | 13 |
| 🏦 | [`lab14.py`](lab14.py) | Validar y comparar los IBAN | 17 |
| ⚠️ | [`lab15.py`](lab15.py) | Leer el fichero de pagos y el aviso del banco | 17 |
| 💸 | [`lab16.py`](lab16.py) | Seguir las transferencias y cuadrar el total | 18 |
| ⏱️ | [`lab17.py`](lab17.py) | Calcular cuánto quedaba en cada momento | 19 |
| 🕒 | [`lab18.py`](lab18.py) | Construir una sola línea de tiempo | 20 |

## 📁 El expediente

| Archivo o carpeta | Contenido |
|---|---|
| `evidencia/correo/` | Diez mensajes `.eml` completos, con cabeceras y adjuntos |
| `evidencia/banco/` | Fichero de pagos, verificación, titulares y movimientos |
| `evidencia/dns.json` | Registros SPF, DKIM y DMARC de los dominios |
| `evidencia/dominios.json` | Fechas de alta de los dominios |
| `evidencia/navegacion.csv` | Páginas que visitó el ordenador de Marta |
| `evidencia/accesos.csv` | Entradas al buzón |
| `evidencia/auditoria.jsonl` | Acciones dentro del buzón |
| `evidencia/llamadas.csv` | Registro de la centralita |

| Programa de apoyo | Para qué sirve |
|---|---|
| [`comun.py`](comun.py) | Lee las pruebas del expediente |
| [`firma.py`](firma.py) | Comprueba firmas DKIM y registros SPF |
| [`crear_caso.py`](crear_caso.py) | Genera el expediente, siempre igual |

> [!NOTE]
> El caso es **ficticio y sintético**. Las firmas DKIM están calculadas de verdad y se pueden verificar con otros programas. Los registros del buzón y del banco son simplificados: espera otros campos en un caso real.

## 🛟 Problemas frecuentes

<details>
<summary><strong>Aparece FileNotFoundError</strong></summary>

Ejecuta antes `crear_caso.py` y comprueba que la terminal está en esta carpeta.

</details>

<details>
<summary><strong>El laboratorio 18 no encuentra la zona horaria</strong></summary>

En Windows puede faltar la base de zonas horarias. Instálala con `pip install tzdata`. Es el único caso en que necesitarás instalar algo.

</details>

<details>
<summary><strong>Un hash no coincide con el del libro</strong></summary>

Los 22 archivos se generan siempre iguales dentro de cada idioma. Comprueba que no has cambiado el generador y que usas la carpeta de la edición que estás leyendo: los hashes de ES y EN son distintos.

</details>

<details>
<summary><strong>¿Puedo usarlos con correos reales?</strong></summary>

Como punto de partida, sí. Trabaja siempre con una copia. Las claves DKIM y los registros SPF salen de `dns.json`, no de internet, así que tendrás que añadir los de tus dominios. El evaluador de SPF y el lector de PDF solo cubren lo que aparece en el caso.

</details>

## ⚖️ Uso

Examina solo buzones, equipos y cuentas para los que tengas autorización. Leer el correo de otra persona puede ser delito, aunque trabaje en tu empresa.

© 2027 Raúl Renales Agüero. El código se distribuye con la [licencia del repositorio](../../LICENSE). El texto del libro no está incluido en ella. Las marcas citadas pertenecen a sus titulares, que no han participado en esta obra.

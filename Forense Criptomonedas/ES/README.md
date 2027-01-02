<p align="center"><img src="../assets/banner-es.png" alt="Forense de criptomonedas" width="100%"></p>

<p align="center">
<img alt="Python: 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-A8480A?style=for-the-badge&logo=python&logoColor=white">
<img alt="Laboratorios: 18" src="https://img.shields.io/badge/Laboratorios-18-2E1C0C?style=for-the-badge">
<img alt="Dependencias: ninguna" src="https://img.shields.io/badge/Dependencias-ninguna-75604A?style=for-the-badge">
<img alt="Sin conexión: sí" src="https://img.shields.io/badge/Sin%20conexión-sí-1F7A5C?style=for-the-badge">
</p>

<p align="center">
<a href="#-puesta-en-marcha">🚀 Empezar</a> ·
<a href="#-laboratorios">🧪 Laboratorios</a> ·
<a href="#-el-expediente">📁 El expediente</a> ·
<a href="#-problemas-frecuentes">🛟 Ayuda</a> ·
<a href="../EN/README.md">🇬🇧 English</a>
</p>

Código de los 18 laboratorios del libro ***Forense de criptomonedas**. Monederos, seguimiento de transacciones y pruebas para el juzgado*, de Raúl Renales Agüero.

> **🪙 El punto de partida.** La cartera de una empresa amanece vacía. Una firma de rastreo asegura, con un 99,9 % de fiabilidad, que el dinero acabó en manos de la directora financiera. El gráfico es muy convincente. También es erróneo.

## 🚀 Puesta en marcha

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Criptomonedas/ES"
python crear_caso.py
python lab01.py
```

El generador crea la carpeta `evidencia/` con 19 archivos. Después, ejecuta los laboratorios en orden. En algunos sistemas el comando es `python3`.

> [!WARNING]
> **Spoiler.** `crear_caso.py` contiene la solución. Ejecútalo sin leerlo si quieres investigar sin pistas.

> [!CAUTION]
> **No envíes dinero a ninguna dirección del caso ni uses sus frases semilla.** Están publicadas: cualquiera podría gastar lo que llegara a ellas.

## 🧪 Laboratorios

| | Programa | Qué practicas | Capítulo |
|:-:|---|---|:-:|
| 🔏 | [`lab01.py`](lab01.py) | Sellar lo recibido | 3 |
| 🪙 | [`lab02.py`](lab02.py) | Leer una transacción de Bitcoin | 3 |
| ⛓️ | [`lab03.py`](lab03.py) | Demostrar que una transacción está en un bloque | 5 |
| 🔎 | [`lab04.py`](lab04.py) | Buscar direcciones y frases en un equipo | 7 |
| 👁️ | [`lab05.py`](lab05.py) | Abrir una cartera que solo mira | 8 |
| 🧩 | [`lab06.py`](lab06.py) | Recuperar la palabra que falta | 9 |
| 🗝️ | [`lab07.py`](lab07.py) | Derivar lo que controla una frase | 9 |
| 🧭 | [`lab08.py`](lab08.py) | Seguir el dinero y saber parar | 11 |
| 🎯 | [`lab09.py`](lab09.py) | Poner a prueba la regla del cambio | 12 |
| 🕸️ | [`lab10.py`](lab10.py) | Deshacer un grupo que acusa a la persona equivocada | 12 |
| 📜 | [`lab11.py`](lab11.py) | Leer los registros de tokens en Ethereum | 13 |
| 👯 | [`lab12.py`](lab12.py) | Encontrar direcciones gemelas | 13 |
| 🌉 | [`lab13.py`](lab13.py) | Medir el azar en un salto de cadena | 14 |
| ⚖️ | [`lab14.py`](lab14.py) | Repartir fondos mezclados con cuatro reglas | 16 |
| 🏦 | [`lab15.py`](lab15.py) | Unir la cadena con una cuenta de exchange | 17 |
| 🔐 | [`lab16.py`](lab16.py) | Verificar una incautación | 18 |
| 💶 | [`lab17.py`](lab17.py) | Valorar en tres fechas | 19 |
| 🕒 | [`lab18.py`](lab18.py) | Construir la cronología | 20 |

## 📁 El expediente

| Carpeta | Contenido |
|---|---|
| `evidencia/btc/` | Transacciones y cabeceras de bloque |
| `evidencia/eth/` | Transacciones y registros de Ethereum |
| `evidencia/tron/` | Movimientos de USDT en TRON |
| `evidencia/papel/` | Copia manuscrita, con una palabra ilegible |
| `evidencia/equipo/` | Archivos del portátil BL-07 |
| `evidencia/cambrea/` | Cuentas, movimientos y accesos del exchange |
| `evidencia/empresa/` | Parte de trabajo, soporte remoto e informe de RescataCoin |
| `direcciones.csv`, `precios.csv`, `acta_incautacion.json` | Etiquetas de direcciones, precios y acta de la incautación |

| Programa de apoyo | Para qué sirve |
|---|---|
| [`comun.py`](comun.py) | Lee las pruebas del expediente |
| [`claves.py`](claves.py) | Criptografía: curvas, hashes y direcciones. Ejecútalo para comprobarla con los ejemplos oficiales |
| [`bip39.txt`](bip39.txt) | Lista oficial de 2048 palabras en inglés |
| [`crear_caso.py`](crear_caso.py) | Genera el expediente, siempre igual |

> [!NOTE]
> El caso es **ficticio y sintético**. Las claves, direcciones y sumas de control están calculadas de verdad. Las transacciones imitan el formato de los exploradores con menos campos y no existen en ninguna cadena. Aprende con ellas el método y espera diferencias en un caso real.

## 🛟 Problemas frecuentes

<details>
<summary><strong>Aparece FileNotFoundError</strong></summary>

Ejecuta antes `crear_caso.py` y comprueba que la terminal está en esta carpeta.

</details>

<details>
<summary><strong>Un hash no coincide con el del libro</strong></summary>

Los 19 archivos se generan siempre iguales dentro de cada idioma. Comprueba que no has cambiado el generador y que usas la carpeta de la edición que estás leyendo: los hashes de ES y EN son distintos.

</details>

<details>
<summary><strong>¿Puedo usarlos con una cartera real?</strong></summary>

No escribas una frase semilla real en estos programas: son didácticos y no protegen los secretos en memoria. Para analizar transacciones reales sirven como punto de partida, pero habrá que adaptar la lectura de los datos.

</details>

## ⚖️ Uso

Examina solo carteras, dispositivos y cuentas para los que tengas autorización. Mover criptomonedas ajenas puede ser delito aunque tu intención sea protegerlas.

© 2027 Raúl Renales Agüero. El código se distribuye con la [licencia del repositorio](../../LICENSE). El texto del libro no está incluido en ella. Las marcas citadas pertenecen a sus titulares, que no han participado en esta obra.

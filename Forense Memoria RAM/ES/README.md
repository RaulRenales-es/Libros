# Laboratorios de «Forense de memoria RAM»

Código de los laboratorios 1 a 15 del libro *Forense de memoria RAM. Captura, procesos ocultos, inyecciones y malware sin archivos*, de Raúl Renales Agüero. El laboratorio 16, con Volatility 3 y un volcado real, está en [`../LINUX`](../LINUX/).

Todos trabajan sobre el **expediente Salitre**: un ordenador de Contabilidad lleva horas conectado a una dirección desconocida, el antivirus no ve nada y en el disco no hay ningún archivo sospechoso. Solo queda la memoria.

> **El caso es ficticio, el volcado es sintético y nada es malicioso.** Un programa genera la memoria. Sus tablas de páginas siguen el formato x86-64 de cuatro niveles, pero los objetos del sistema son una versión simplificada inspirada en Windows. Sirven para aprender el método; sus desplazamientos no valen para un Windows real.

## Requisitos

- Python 3.10 o posterior, sin nada más que instalar
- Unos 40 MB libres

## Puesta en marcha

Abre una terminal en esta carpeta:

```bash
python crear_caso.py
python lab01.py
```

El generador crea `evidencia/`. Ejecuta después los laboratorios en orden. En algunos sistemas el comando es `python3`.

**Aviso de spoiler:** `crear_caso.py` contiene la solución. Ejecútalo sin leerlo si quieres investigar sin pistas.

## Laboratorios

| Programa | Qué practicas | Capítulo |
|---|---|:-:|
| [`lab01.py`](lab01.py) | Sellar el volcado, contrastar tamaño y rangos | 6 |
| [`lab02.py`](lab02.py) | Calcular de qué segundo es cada página | 7 |
| [`lab03.py`](lab03.py) | Traducir direcciones virtuales a físicas | 8 |
| [`lab04.py`](lab04.py) | Buscar texto en físico y por proceso | 9 |
| [`lab05.py`](lab05.py) | Recorrer la lista de procesos en los dos sentidos | 10 |
| [`lab06.py`](lab06.py) | Encontrar un proceso oculto con vista cruzada | 11 |
| [`lab07.py`](lab07.py) | Dibujar el árbol y detectar impostores | 12 |
| [`lab08.py`](lab08.py) | Valorar zonas de memoria ejecutables sin archivo | 13 |
| [`lab09.py`](lab09.py) | Detectar funciones alteradas | 14 |
| [`lab10.py`](lab10.py) | Localizar hilos que empiezan fuera de todo módulo | 15 |
| [`lab11.py`](lab11.py) | Extraer un ejecutable y descifrar su configuración | 16 |
| [`lab12.py`](lab12.py) | Desenvolver un programa guardado en el registro | 17 |
| [`lab13.py`](lab13.py) | Encontrar un controlador oculto | 18 |
| [`lab14.py`](lab14.py) | Unir conexiones de memoria y registro del proxy | 19 |
| [`lab15.py`](lab15.py) | Construir la cronología | 20 |

## Archivos

| Archivo | Contenido |
|---|---|
| `comun.py` | Lector de memoria: traducción de direcciones y objetos |
| `crear_caso.py` | Generador del expediente |
| `evidencia/memoria.raw` | Volcado físico de 32 MiB |
| `evidencia/captura.json` | Notas de la captura |
| `evidencia/pagefile.bin` | Fragmento del archivo de paginación |
| `evidencia/proxy.csv` | Registro del proxy |
| `evidencia/disco/` | Copias de los programas instalados |

## Problemas frecuentes

**`FileNotFoundError` al ejecutar un laboratorio.** Ejecuta antes `crear_caso.py` y comprueba que la terminal está en esta carpeta.

**Mi hash no coincide con el del libro.** El volcado se genera siempre igual. Si difiere, comprueba que no has modificado `crear_caso.py`.

**Abro `memoria.raw` con Volatility y no reconoce nada.** Es lo esperado: no es la memoria de un sistema comercial. Para usar Volatility tienes el volcado de [`../LINUX`](../LINUX/).

## Uso

© 2027 Raúl Renales Agüero. El código se distribuye con la [licencia del repositorio](../../LICENSE). El texto del libro no está incluido en ella.

Captura y examina solo sistemas para los que tengas autorización.

# Laboratorios de «Forense de agentes y sistemas de IA»

Código de los 13 laboratorios del libro *Forense de agentes y sistemas de IA. Reconstruir qué hizo una máquina, quién lo autorizó y qué se puede demostrar*, de Raúl Renales Agüero.

Todos trabajan sobre un mismo caso, el **expediente Aldaba**: un agente de IA del departamento de Compras cambia la cuenta bancaria de un proveedor y el dinero acaba en otro sitio. Tu trabajo es averiguar qué hizo el agente, quién lo autorizó y qué se puede demostrar.

> **El caso es ficticio y los registros son sintéticos.** Los genera un programa, no un modelo de IA real, y su formato no es el de ningún producto comercial. Sirven para practicar el método, no para sacar conclusiones sobre un producto.

## Requisitos

- Python 3.10 o posterior
- Nada más: solo se usa la biblioteca estándar. No hace falta conexión, cuenta de IA ni tarjeta gráfica.

## Puesta en marcha

Abre una terminal en esta carpeta y genera las pruebas:

```bash
python crear_caso.py
```

Se creará la carpeta `evidencia/`. Después ejecuta los laboratorios en orden:

```bash
python lab01.py
python lab02.py
```

En algunos sistemas el comando es `python3` en lugar de `python`.

**Aviso de spoiler:** `crear_caso.py` contiene la solución del caso. Ejecútalo sin leerlo si quieres investigar sin pistas.

## Laboratorios

| Programa | Qué practicas | Capítulo |
|---|---|:-:|
| [`lab01.py`](lab01.py) | Inventariar las pruebas y sellarlas con SHA-256 | 6 |
| [`lab02.py`](lab02.py) | Medir la cobertura: qué contiene cada fuente y entre qué horas | 6 |
| [`lab03.py`](lab03.py) | Estimar el desfase de reloj entre dos fuentes | 7 |
| [`lab04.py`](lab04.py) | Dibujar el árbol de ejecución de una sesión | 8 |
| [`lab05.py`](lab05.py) | Encontrar texto oculto en los correos | 9 |
| [`lab06.py`](lab06.py) | Recuperar un recuerdo borrado de una base SQLite | 10 |
| [`lab07.py`](lab07.py) | Averiguar qué versión de un documento leyó el agente | 11 |
| [`lab08.py`](lab08.py) | Cotejar las llamadas a herramientas en tres fuentes | 12 |
| [`lab09.py`](lab09.py) | Comparar lo mostrado, lo aprobado y lo ejecutado | 13 |
| [`lab10.py`](lab10.py) | Verificar una cadena de auditoría y ver sus límites | 14 |
| [`lab11.py`](lab11.py) | Medir qué datos se intentó enviar y hacia dónde | 15 |
| [`lab12.py`](lab12.py) | Calcular intervalos de confianza para repeticiones | 16 |
| [`lab13.py`](lab13.py) | Reunir las fuentes en una sola cronología | 19 |

`lab04.py` muestra por defecto la sesión `S-1058`. Para ver la otra:

```bash
python lab04.py S-1031
```

## Archivos

| Archivo | Contenido |
|---|---|
| `comun.py` | Funciones compartidas: lectura de JSONL, forma canónica y SHA-256 |
| `crear_caso.py` | Generador del expediente |
| `evidencia/` | Pruebas del caso. Se crea al ejecutar el generador |
| `manifiesto.txt` | Hashes de las pruebas. Lo crea `lab01.py` |

Dentro de `evidencia/` encontrarás:

| Fuente | Qué es |
|---|---|
| `transcript.jsonl` | Transcripción exportada de las sesiones |
| `spans.jsonl` | Trazas de ejecución, sin contenido |
| `gateway.jsonl` | Registro de la pasarela de herramientas |
| `approvals.jsonl` | Aprobaciones humanas y texto mostrado |
| `audit.jsonl`, `audit.anchor` | Auditoría encadenada y su ancla |
| `memory.sqlite` | Memoria persistente del agente |
| `mail/` | Correos recibidos |
| `kb/`, `kb_copia/` | Procedimiento actual y copia de seguridad |
| `erp.csv` | Cambios y pagos en el ERP |
| `config/agent.json` | Configuración del agente |

## Problemas frecuentes

**`FileNotFoundError` al ejecutar un laboratorio.** Ejecuta antes `crear_caso.py` y comprueba que la terminal está en esta carpeta.

**El hash de `memory.sqlite` no coincide con el del libro.** Es normal: el archivo incluye la versión de SQLite de tu equipo. También cambia el hash del manifiesto.

**Quiero empezar de cero.** Vuelve a ejecutar `crear_caso.py`. Sobrescribe las pruebas originales.

## Uso

El código puede adaptarse y utilizarse en trabajos propios. © 2027 Raúl Renales Agüero.

Aplica estas técnicas solo a sistemas y datos para los que tengas autorización.

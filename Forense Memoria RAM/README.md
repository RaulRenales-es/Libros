# Forense de memoria RAM · RAM Forensics

**[Castellano](#castellano) · [English](#english)**

| Carpeta / Folder | Contenido / Contents |
|---|---|
| [`ES/`](ES/) | Laboratorios 1 a 15 en castellano · [instrucciones](ES/README.md) |
| [`EN/`](EN/) | Labs 1 to 15 in English · [instructions](EN/README.md) |
| [`LINUX/`](LINUX/) | Laboratorio 16: Volatility 3 y un volcado real / Lab 16: Volatility 3 and a real image · [README](LINUX/README.md) |

---

## Castellano

Laboratorios del libro *Forense de memoria RAM. Captura, procesos ocultos, inyecciones y malware sin archivos*, de Raúl Renales Agüero.

Investigan el **expediente Salitre**: un ordenador con el antivirus en verde, el disco limpio y una conexión que nadie sabe explicar. Con ellos practicarás cómo:

- sellar un volcado y medir cuánto cambió la memoria mientras se copiaba;
- traducir direcciones y buscar texto sin engañarte;
- sacar a la luz procesos y controladores ocultos;
- distinguir una inyección de un falso positivo;
- extraer código, descifrar su configuración y unirla con la red;
- aplicar lo mismo a un Linux real con Volatility 3.

### Empezar

Necesitas Python 3.10 o posterior. Solo el laboratorio 16 requiere instalar algo más.

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Memoria RAM/ES"
python crear_caso.py
python lab01.py
```

### Ten en cuenta

- El caso es ficticio y ningún archivo contiene código malicioso. Algún antivirus puede avisar por el parecido de los datos.
- `ES` y `EN` contienen los mismos laboratorios. Usa una sola: los nombres de archivos y funciones cambian.
- Captura y examina solo sistemas para los que tengas autorización.

---

## English

Labs for the book *RAM Forensics. Capture, hidden processes, injection and fileless malware*, by Raúl Renales Agüero.

They investigate **the Salitre file**: a computer with a green antivirus, a clean disk and a connection nobody can explain. You will practise how to:

- seal a memory image and measure how much memory changed while it was copied;
- translate addresses and search for text without fooling yourself;
- bring hidden processes and drivers to light;
- tell an injection from a false positive;
- extract code, decrypt its configuration and join it with the network;
- apply the same to a real Linux system with Volatility 3.

### Getting started

You need Python 3.10 or later. Only lab 16 requires installing anything else.

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Memoria RAM/EN"
python make_case.py
python lab01.py
```

### Please note

- The case is fictional and no file contains malicious code. Some antivirus products may raise an alert because the data looks similar.
- `ES` and `EN` contain the same labs. Use only one: file and function names change.
- Only capture and examine systems you are authorised to examine.

---

© 2027 Raúl Renales Agüero · [Licencia del repositorio / Repository licence](../LICENSE)

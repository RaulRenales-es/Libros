# Forense de agentes y sistemas de IA · AI Agent and System Forensics

**[Castellano](#castellano) · [English](#english)**

| Idioma / Language | Carpeta / Folder | Instrucciones / Instructions |
|---|---|---|
| Castellano | [`ES/`](ES/) | [ES/README.md](ES/README.md) |
| English | [`EN/`](EN/) | [EN/README.md](EN/README.md) |

---

## Castellano

Laboratorios del libro *Forense de agentes y sistemas de IA. Reconstruir qué hizo una máquina, quién lo autorizó y qué se puede demostrar*, de Raúl Renales Agüero.

Son 13 programas cortos en Python que investigan un mismo caso, el **expediente Aldaba**: un agente de IA del departamento de Compras cambia la cuenta bancaria de un proveedor y el dinero acaba en otro sitio. Con ellos practicarás cómo:

- inventariar y sellar las pruebas, y corregir relojes que no coinciden;
- reconstruir lo que hizo el agente, paso a paso;
- encontrar instrucciones ocultas en un correo y recuperar un recuerdo borrado;
- comparar lo que se mostró, lo que se aprobó y lo que se ejecutó;
- comprobar la integridad de los registros y reunirlo todo en una cronología.

### Empezar

Necesitas Python 3.10 o posterior. No hay que instalar nada más ni tener una cuenta de IA.

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Agentes IA/ES"
python crear_caso.py
python lab01.py
```

`crear_caso.py` genera las pruebas y contiene la solución del caso: ejecútalo sin leerlo si quieres investigar sin pistas. La lista completa de laboratorios, con su capítulo del libro, está en [ES/README.md](ES/README.md).

### Ten en cuenta

- El caso es ficticio y los registros son sintéticos. No describen el comportamiento de ningún producto real.
- Las dos carpetas contienen los mismos laboratorios. Usa una sola: los nombres de archivos y funciones cambian con el idioma.
- Aplica estas técnicas solo a sistemas y datos para los que tengas autorización.

---

## English

Labs for the book *AI Agent and System Forensics. Reconstructing what a machine did, who authorised it and what can be proved*, by Raúl Renales Agüero.

These 13 short Python programs investigate a single case, **the Aldaba file**: an AI agent in a purchasing department changes a supplier's bank account and the money ends up somewhere else. You will practise how to:

- inventory and seal evidence, and correct clocks that disagree;
- reconstruct what the agent did, step by step;
- find hidden instructions in an email and recover a deleted memory;
- compare what was shown, what was approved and what was executed;
- check log integrity and bring everything together in a timeline.

### Getting started

You need Python 3.10 or later. There is nothing else to install, and no AI account is required.

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd "Libros/Forense Agentes IA/EN"
python make_case.py
python lab01.py
```

`make_case.py` generates the evidence and contains the solution to the case: run it without reading it if you want to investigate without clues. The full list of labs, with the matching book chapters, is in [EN/README.md](EN/README.md).

### Please note

- The case is fictional and the logs are synthetic. They do not describe the behaviour of any real product.
- Both folders contain the same labs. Use only one: file and function names change with the language.
- Only apply these techniques to systems and data you are authorised to examine.

---

© 2027 Raúl Renales Agüero · [Licencia del repositorio / Repository licence](../LICENSE)

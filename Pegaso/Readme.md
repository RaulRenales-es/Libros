# 🔎 FORENSE LINUX A FONDO

### De cero a analista DFIR con 25 laboratorios prácticos: resolviendo el caso Pegaso

**Autor: Raúl Renales Agüero**

![DFIR](https://img.shields.io/badge/Disciplina-DFIR-blue)
![Linux](https://img.shields.io/badge/Sistema-Linux-0078D6)
![Laboratorios](https://img.shields.io/badge/Laboratorios-25-green)
![Nivel](https://img.shields.io/badge/Nivel-Iniciación%20a%20Avanzado-orange)
![Idioma](https://img.shields.io/badge/Idioma-Español-red)


## 📖 Acerca del libro

Bienvenido al repositorio oficial de laboratorios prácticos del libro
**FORENSE LINUX A FONDO**, volumen 3 de la serie *Aprende DFIR con Casos Reales*.

Este espacio contiene los recursos necesarios para completar los 25
laboratorios que acompañan al libro, uno por capítulo, diseñados para
desarrollar de manera progresiva las competencias necesarias para
investigar incidentes en servidores Linux.

A través del **caso Pegaso**, te incorporarás al equipo de Faro DFIR
para investigar el ataque sufrido por Moncayo Vehículos Industriales,
un fabricante de camiones de Zaragoza: un actor que entra por el portal
de proveedores, salta de servidor en servidor, se lleva los planos de
una tractora eléctrica secreta y altera en el sistema de fabricación
el par de apriete de las tuercas de rueda. Tendrás que leer los
resultados de las herramientas, formular hipótesis, correlacionar
artefactos y reconstruir lo que ocurrió, con un cambio de hora en
mitad del ataque para complicar las cosas.

No se trata únicamente de aprender a utilizar herramientas forenses,
sino de aprender a pensar como un investigador.

---

## 🎯 Objetivos de aprendizaje

* Aplicar una metodología de respuesta en vivo sin destruir evidencias volátiles.
* Comprender los sistemas de ficheros ext4 y XFS, LVM y sus marcas de tiempo.
* Interpretar registros de syslog, journald, auditd y sesiones (wtmp, btmp, lastlog, wtmpdb).
* Reconstruir accesos SSH, actividad de usuarios y movimientos laterales.
* Detectar webshells, escaladas de privilegios, persistencias y rootkits.
* Investigar contenedores Docker y bases de datos PostgreSQL.
* Analizar memoria RAM de Linux con Volatility 3.
* Identificar mando y control y exfiltración en registros de red.
* Construir supertimelines normalizadas en UTC.
* Verificar la integridad de los ficheros mediante hashes.
* Documentar hallazgos y elaborar conclusiones justificadas.

---

## 📂 Acceso a los laboratorios

Cada laboratorio se distribuye en su propio fichero ZIP, con una
solución comentada independiente.

|Laboratorio|Tema|Acceso a los recursos|Solución|
|:-:|-|-|-|
|01|Método antes que comandos|[📁 Laboratorio 01](./lab-01.zip)|[📄 Solución 01](./Soluciones_Pegaso.md#laboratorio-01-ordenar-la-recogida-y-auditar-un-registro-de-actuaciones)|
|02|El laboratorio|[📁 Laboratorio 02](./lab-02.zip)|[📄 Solución 02](./Soluciones_Pegaso.md#laboratorio-02-verificar-y-montar-una-imagen)|
|03|Respuesta en vivo|[📁 Laboratorio 03](./lab-03.zip)|[📄 Solución 03](./Soluciones_Pegaso.md#laboratorio-03-el-impostor-en-proc)|
|04|Adquisición|[📁 Laboratorio 04](./lab-04.zip)|[📄 Solución 04](./Soluciones_Pegaso.md#laboratorio-04-leer-los-registros-de-adquisición)|
|05|ext4 a fondo|[📁 Laboratorio 05](./lab-05.zip)|[📄 Solución 05](./Soluciones_Pegaso.md#laboratorio-05-leer-inodos-de-ext4)|
|06|XFS y LVM|[📁 Laboratorio 06](./lab-06.zip)|[📄 Solución 06](./Soluciones_Pegaso.md#laboratorio-06-la-historia-de-un-grupo-de-volúmenes)|
|07|Borrados, diario y línea temporal|[📁 Laboratorio 07](./lab-07.zip)|[📄 Solución 07](./Soluciones_Pegaso.md#laboratorio-07-la-línea-temporal-de-srv-portal)|
|08|syslog y rsyslog|[📁 Laboratorio 08](./lab-08.zip)|[📄 Solución 08](./Soluciones_Pegaso.md#laboratorio-08-tres-servidores-dos-zonas-y-un-cambio-de-hora)|
|09|journald|[📁 Laboratorio 09](./lab-09.zip)|[📄 Solución 09](./Soluciones_Pegaso.md#laboratorio-09-campos-de-confianza-y-una-rotación-sospechosa)|
|10|Inicios de sesión|[📁 Laboratorio 10](./lab-10.zip)|[📄 Solución 10](./Soluciones_Pegaso.md#laboratorio-10-tres-versiones-de-la-misma-noche)|
|11|auditd|[📁 Laboratorio 11](./lab-11.zip)|[📄 Solución 11](./Soluciones_Pegaso.md#laboratorio-11-la-sesión-3911)|
|12|Historiales y artefactos de usuario|[📁 Laboratorio 12](./lab-12.zip)|[📄 Solución 12](./Soluciones_Pegaso.md#laboratorio-12-el-historial-de-deploy-en-srv-portal)|
|13|SSH a fondo|[📁 Laboratorio 13](./lab-13.zip)|[📄 Solución 13](./Soluciones_Pegaso.md#laboratorio-13-huellas-y-destinos)|
|14|La puerta web|[📁 Laboratorio 14](./lab-14.zip)|[📄 Solución 14](./Soluciones_Pegaso.md#laboratorio-14-el-registro-de-accesos-del-viernes)|
|15|Escalada de privilegios e integridad|[📁 Laboratorio 15](./lab-15.zip)|[📄 Solución 15](./Soluciones_Pegaso.md#laboratorio-15-lo-que-el-atacante-tocó-y-lo-que-no)|
|16|Persistencia|[📁 Laboratorio 16](./lab-16.zip)|[📄 Solución 16](./Soluciones_Pegaso.md#laboratorio-16-separar-el-grano-de-la-paja-en-etcsystemd)|
|17|Rootkits|[📁 Laboratorio 17](./lab-17.zip)|[📄 Solución 17](./Soluciones_Pegaso.md#laboratorio-17-usuario-o-núcleo)|
|18|Contenedores|[📁 Laboratorio 18](./lab-18.zip)|[📄 Solución 18](./Soluciones_Pegaso.md#laboratorio-18-reconstruir-un-contenedor-que-se-borró)|
|19|La base de datos del MES y las copias que no se dejaron borrar|[📁 Laboratorio 19](./lab-19.zip)|[📄 Solución 19](./Soluciones_Pegaso.md#laboratorio-19-el-registro-el-wal-y-las-tuplas-muertas)|
|20|Antiforense|[📁 Laboratorio 20](./lab-20.zip)|[📄 Solución 20](./Soluciones_Pegaso.md#laboratorio-20-diez-anomalías)|
|21|La memoria con Volatility 3|[📁 Laboratorio 21](./lab-21.zip)|[📄 Solución 21](./Soluciones_Pegaso.md#laboratorio-21-la-memoria-de-srv-portal)|
|22|La red|[📁 Laboratorio 22](./lab-22.zip)|[📄 Solución 22](./Soluciones_Pegaso.md#laboratorio-22-balizas-y-subidas)|
|23|La supertimeline|[📁 Laboratorio 23](./lab-23.zip)|[📄 Solución 23](./Soluciones_Pegaso.md#laboratorio-23-cinco-fuentes-tres-zonas)|
|24|El informe|[📁 Laboratorio 24](./lab-24.zip)|[📄 Solución 24](./Soluciones_Pegaso.md#laboratorio-24-corrige-este-informe)|
|25|Caso final|[📁 Laboratorio 25](./lab-25.zip)|[📄 Solución 25](./Soluciones_Pegaso.md#laboratorio-25-caso-final-frenos-y-ejes-del-jalón)|


---

## 📦 Contenido de los laboratorios

Cada ZIP contiene una carpeta `lab-XX` con:

|Recurso|Descripción|
|-|-|
|LEEME.txt|Enunciado del laboratorio: objetivo, contexto, ficheros disponibles y preguntas.|
|MANIFIESTO.txt|Relación de ficheros con su hash SHA-256 y la descripción de su origen.|
|Ficheros .txt|Registros y salidas de herramientas en texto plano.|
|Ficheros .csv|Resultados tabulares, como las salidas de Volatility 3 o los inventarios.|

Las soluciones comentadas de los 25 laboratorios están fuera de los ZIP,
en el fichero [`Soluciones_Pegaso.md`](./Soluciones_Pegaso.md).

---

## 🔬 Exportaciones, no evidencias originales

En este libro no descargarás imágenes de disco, volcados de memoria
ni binarios.

Cada laboratorio proporciona **exportaciones en texto**: los resultados
que las herramientas forenses produjeron al procesar las evidencias
originales del caso. Solo hay dos formatos:

|Formato|Aplicación|
|-|-|
|CSV|Resultados tabulares (UTF-8, separador coma).|
|TXT|Registros del sistema y salidas de herramientas en texto plano.|

Por ejemplo, en lugar de recibir la imagen de una partición ext4,
recibirás la salida de `istat` o de `debugfs` sobre los inodos
relevantes. En lugar de una imagen de memoria de 64 GB, trabajarás con
las salidas de los complementos de Volatility 3. En lugar del journal
binario, con lo que `journalctl -o verbose` mostró de él.

### ¿Por qué trabajar con exportaciones?

1. **Accesibilidad.** Una imagen de disco puede ocupar cientos de
gigabytes; sus resultados procesados, unos pocos kilobytes.
2. **Seguridad.** Se evita distribuir ejecutables que simulan
comportamientos propios del malware, como implantes o rootkits.
3. **Realismo profesional.** Muchos analistas trabajan con resultados
obtenidos por otros investigadores, equipos de adquisición o
sistemas automatizados, sin acceso directo a las evidencias originales.

Esta metodología permite centrar el aprendizaje en la interpretación,
la correlación y el razonamiento forense.

> [!IMPORTANT]
> Las exportaciones son resultados derivados de las evidencias originales.
> Su análisis no sustituye completamente al examen de dichas evidencias
> y puede estar condicionado por las capacidades y limitaciones de las
> herramientas utilizadas para generarlas.

---

## 🛡️ Integridad y trazabilidad

Cada laboratorio incluye un fichero `MANIFIESTO.txt` que documenta,
para cada fichero:

* Nombre del fichero.
* Hash SHA-256.
* Descripción de su origen: servidor, evidencia (EV-01, EV-04…),
artefacto y, cuando procede, la orden que produjo la salida.

La comprobación de integridad debe ser el primer paso de cualquier
laboratorio.

### Verificación desde Linux

```bash
cd lab-05
sha256sum *.txt
```

### Verificación desde Windows con PowerShell

```powershell
Get-FileHash -Path ".\01_inodo_var_tmp_font_unix_kworkerd.txt" -Algorithm SHA256
```

### Verificación desde Windows con CertUtil

```cmd
certutil -hashfile 01_inodo_var_tmp_font_unix_kworkerd.txt SHA256
```

El resultado obtenido debe compararse con el valor SHA-256 registrado
en el manifiesto correspondiente.

> [!WARNING]
> Si los valores no coinciden, no continúes con el análisis hasta
> determinar el motivo de la discrepancia. Descarga nuevamente el
> fichero y repite la verificación.

La coincidencia del hash permite comprobar la integridad del fichero
respecto al valor de referencia, pero no demuestra por sí sola la
autenticidad de la evidencia original ni garantiza la corrección
del procesamiento realizado.

---

## 🏷️ Nomenclatura de los ficheros

Los ficheros utilizan una nomenclatura común que facilita su
identificación y trazabilidad:

```text
NN_descripcion.ext
```

Ejemplo:

```text
01_inodo_var_tmp_font_unix_kworkerd.txt
```

|Elemento|Significado|
|-|-|
|01|Orden del fichero dentro del laboratorio (el mismo en que lo cita el enunciado).|
|inodo_var_tmp_font_unix_kworkerd|Artefacto o fuente: aquí, el inodo de `/var/tmp/.font-unix/kworkerd`.|
|.txt|Formato del fichero.|

---

## ⏱️ Zonas horarias

Todo el caso se razona en **UTC**. Sin embargo, algunos ficheros están
en hora local a propósito, porque así los escriben los sistemas reales
(por ejemplo, el syslog tradicional de Rocky Linux o el registro de
PostgreSQL). El enunciado de cada laboratorio indica la zona de cada
fuente. Trabaja con tu estación en UTC (`export TZ=UTC`) y documenta
siempre la conversión que apliques.

---

## 🧰 Entorno de trabajo recomendado

Para resolver los laboratorios basta con:

* Un equipo con Linux, o con Windows y WSL.
* Un editor de texto como Visual Studio Code o Vim.
* Las utilidades habituales de la línea de órdenes: `grep`, `awk`, `sort`, `sed`, `date`, `sha256sum`.
* LibreOffice Calc, Excel o un visor de CSV.
* Python 3, opcional, para automatizar conversiones de tiempo y filtros.

Para ampliar conocimientos y reproducir los análisis en tu propio
laboratorio (apartados *Para practicar* del libro), pueden resultar
útiles estas herramientas:

|Herramienta|Aplicación|
|-|-|
|[Volatility 3](https://github.com/volatilityfoundation/volatility3)|Análisis forense de memoria RAM.|
|[AVML](https://github.com/microsoft/avml)|Adquisición de memoria en Linux.|
|[UAC](https://github.com/tclahr/uac)|Triaje y recogida de artefactos en sistemas Unix.|
|[The Sleuth Kit](https://www.sleuthkit.org/)|Análisis de sistemas de ficheros y recuperación de borrados.|
|[Plaso](https://github.com/log2timeline/plaso)|Generación de supertimelines.|
|[Timesketch](https://github.com/google/timesketch)|Análisis colaborativo de líneas temporales.|
|[Velociraptor](https://docs.velociraptor.app/)|Recogida y caza de artefactos a escala.|
|[CyberChef](https://gchq.github.io/CyberChef/)|Transformación, decodificación y análisis de datos.|

No es necesario instalar todas las herramientas para completar los
laboratorios. Cada capítulo del libro proporciona las indicaciones
correspondientes.

---

## 🧭 Metodología de resolución

Se recomienda seguir el siguiente procedimiento en cada laboratorio:

1. Leer el capítulo correspondiente del libro.
2. Comprender el contexto de la investigación.
3. Descargar los recursos del laboratorio.
4. Leer el `LEEME.txt` y revisar el `MANIFIESTO.txt`.
5. Verificar los hashes SHA-256.
6. Identificar la zona horaria de cada fuente y normalizar a UTC.
7. Analizar los resultados y localizar los hallazgos relevantes.
8. Correlacionar la información con otros artefactos.
9. Formular y contrastar hipótesis.
10. Documentar las respuestas y conclusiones.
11. Consultar la solución comentada.
12. Completar las actividades del apartado *Para practicar*.

### Documentación de hallazgos

Puedes utilizar la siguiente estructura para registrar los resultados
de tu investigación:

|Fecha (UTC)|Hora (UTC)|Descripción del hallazgo|Fuente|Host|Grado de certeza|Comentarios|
|-|-|-|-|-|-|-|
||||||||

Diferencia siempre entre los hechos observados, las inferencias
realizadas y las hipótesis pendientes de confirmar.

---

## 🧪 Para practicar

Las herramientas forenses no se aprenden únicamente leyendo sus
resultados.

Por este motivo, los apartados **Para practicar** del libro proponen
actividades que te permitirán generar los artefactos en tu propia
máquina virtual Linux y procesarlos con las herramientas reales.

Estas actividades te ayudarán a comprender:

* Cómo se generan los artefactos.
* Qué información guarda Linux y dónde.
* Cómo se procesan las evidencias.
* Qué representa cada campo de una salida.
* Qué limitaciones tiene cada herramienta.
* Cómo reproducir y validar un hallazgo.

Utiliza máquinas virtuales desechables, con instantáneas, y nunca
pruebes técnicas sobre sistemas de terceros sin autorización.

---

## 📥 Descarga de los recursos

Puedes descargar individualmente los ficheros de cada laboratorio
desde la tabla anterior.

También puedes clonar el repositorio completo mediante Git:

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd Libros/Pegaso
```

Si ya tienes una copia local del repositorio, puedes actualizarla
mediante:

```bash
git pull
```

Repositorio oficial:

https://github.com/RaulRenales-es/Libros/tree/main/Pegaso

---

## ⚠️ Aviso sobre las soluciones

Cada laboratorio dispone de una solución comentada que permite
contrastar los resultados obtenidos durante el análisis.

Sin embargo, te recomiendo seguir una regla sencilla:

> **No consultes la solución hasta haber escrito tus propias respuestas.**

En este oficio, el valor no está únicamente en llegar a la respuesta
correcta, sino en ser capaz de justificar con evidencias por qué
esa respuesta es correcta.

---

## 📊 Seguimiento del aprendizaje

Utiliza esta lista como referencia para registrar tu progreso
en una copia local del documento.

* [ ] Laboratorio 01. Método antes que comandos
* [ ] Laboratorio 02. El laboratorio
* [ ] Laboratorio 03. Respuesta en vivo
* [ ] Laboratorio 04. Adquisición
* [ ] Laboratorio 05. ext4 a fondo
* [ ] Laboratorio 06. XFS y LVM
* [ ] Laboratorio 07. Borrados, diario y línea temporal
* [ ] Laboratorio 08. syslog y rsyslog
* [ ] Laboratorio 09. journald
* [ ] Laboratorio 10. Inicios de sesión
* [ ] Laboratorio 11. auditd
* [ ] Laboratorio 12. Historiales y artefactos de usuario
* [ ] Laboratorio 13. SSH a fondo
* [ ] Laboratorio 14. La puerta web
* [ ] Laboratorio 15. Escalada de privilegios e integridad
* [ ] Laboratorio 16. Persistencia
* [ ] Laboratorio 17. Rootkits
* [ ] Laboratorio 18. Contenedores
* [ ] Laboratorio 19. La base de datos del MES y las copias que no se dejaron borrar
* [ ] Laboratorio 20. Antiforense
* [ ] Laboratorio 21. La memoria con Volatility 3
* [ ] Laboratorio 22. La red
* [ ] Laboratorio 23. La supertimeline
* [ ] Laboratorio 24. El informe
* [ ] Laboratorio 25. Caso final

---

## 🎓 Finalidad educativa

Los materiales de este repositorio han sido desarrollados con fines
formativos y están orientados al aprendizaje de la informática
forense, la investigación de incidentes y la ciberseguridad defensiva.

El caso Pegaso es un escenario ficticio: las empresas, las personas,
las direcciones IP (rangos reservados para documentación), los dominios
(`.example`), las claves y los hashes son inventados.

---

## 🐛 Erratas y sugerencias

Si detectas errores en los materiales, inconsistencias en los
resultados, problemas con los hashes o posibles mejoras, puedes
comunicarlos mediante el apartado de incidencias del repositorio.

[Comunicar una incidencia](https://github.com/RaulRenales-es/Libros/issues)

Para facilitar su resolución, indica el número de laboratorio,
el fichero afectado y una descripción detallada del problema.

---

## 👤 Sobre el autor

**Raúl Renales Agüero**

Profesional de la ciberseguridad, especializado en informática
forense, respuesta a incidentes, operaciones de seguridad y formación.

* GitHub: [RaulRenales-es](https://github.com/RaulRenales-es)
* Autor de FORENSE WINDOWS A FONDO y FORENSE LINUX A FONDO.

---

## © Derechos de autor

© 2027 Raúl Renales Agüero.

Material complementario del libro **FORENSE LINUX A FONDO**.

La disponibilidad pública de estos materiales no implica una cesión
de los derechos de propiedad intelectual. Su utilización estará
sujeta a las condiciones de licencia aplicables.

---

**25 laboratorios. Un caso. Cinco servidores. Una investigación.**

**Tu objetivo no es encontrar respuestas, sino demostrar qué ocurrió.**

### 🔎 Bienvenido al caso Pegaso.



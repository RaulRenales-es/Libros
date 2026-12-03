# Solucionario · Laboratorio 24 · El informe del caso Tinta Roja

Material: `lab-24.zip` (encargo de la dirección jurídica, plantilla del anexo F y relación de herramientas y versiones) y los resultados de los laboratorios 1 a 23.

Este laboratorio no tiene una única respuesta correcta. Lo que sigue son textos modelo y los criterios para corregir: los datos que deben aparecer, con su fuente, y los errores que hay que detectar. Todas las horas están en UTC. La hora peninsular de noviembre es UTC+1.

---

**1. Objeto del informe.**

El encargo (`L24_encargo_direccion_juridica.docx`, ref. DJ-2026-121, 23/11/2026) plantea siete cuestiones. El objeto debe convertirlas en preguntas que el perito pueda contestar con evidencias, sin cambiar su alcance.

> **4. Objeto del informe.** Por encargo de la Dirección Jurídica de Meridiano Distribución de Publicaciones S.A. (Nuria Campos, ref. DJ-2026-121, de 23/11/2026), se emite este informe sobre el incidente de seguridad detectado el 04/11/2026, a partir de las evidencias EV-01 a EV-07 adquiridas por el CSIRT el 04/11/2026. El informe responde a las siguientes preguntas:
> 1. ¿Cómo y cuándo se produjo el acceso inicial a la red de Meridiano?
> 2. ¿Cómo se obtuvieron privilegios de administración del dominio y qué circunstancias internas lo facilitaron?
> 3. ¿Qué sistemas se vieron afectados y cuáles no han podido examinarse?
> 4. ¿Qué información salió de la organización (volumen, carpetas, destino) y si incluye datos personales?
> 5. ¿Cuándo y cómo se cifraron los ficheros y cuántos?
> 6. ¿Existen elementos técnicos comunes con los incidentes sufridos la misma semana por otras empresas del sector?
> 7. ¿Afectó el ataque a la planificación del reparto de las papeletas electorales y hay indicios de alteración de esa información?
>
> Quedan fuera del objeto la identificación de los autores, que corresponde a la investigación policial, y cualquier hecho ajeno al incidente que aparezca en las evidencias.

**Criterios de corrección:**
- Las preguntas hablan de **sistemas y cuentas**, no de personas. «¿Quién lo hizo?» no es una pregunta del objeto.
- La pregunta 2 recoge la preocupación de la directora («si alguna práctica interna lo facilitó») sin convertirla en una búsqueda de culpables.
- La pregunta 4 incluye los datos personales: la dirección jurídica los necesita para completar la notificación a la AEPD.
- La exclusión de la autoría y de los hallazgos ajenos se escribe aquí, no solo en las limitaciones.

---

**2. Alcance y limitaciones.**

Se pedían al menos cuatro limitaciones reales. Estas son las del caso, con su efecto sobre las conclusiones:

| # | Limitación | Fuente | Efecto |
| --- | --- | --- | --- |
| 1 | **PC-SIST01 no se adquirió.** Desde él se abrió el 30/10 la sesión RDP de adm-jsoler que quedó desconectada en PC-CONTA03. | Biblia del caso; registro de actuaciones (lab 1); 4778/4779 de PC-CONTA03 (lab 13) | No se puede comprobar si ese equipo está comprometido ni descartar que la credencial se obtuviera también allí. |
| 2 | **El registro de seguridad de FS01 se borró** a las 04/11 02:59:12 (`wevtutil cl`, 1102/104) y solo se recuperó en parte con EVTXtract. | Labs 14 y 20 | Hay huecos en los inicios de sesión de FS01. Las conclusiones sobre FS01 se apoyan en fuentes independientes ($J, ShellBags, Prefetch, tareas, servicios). |
| 3 | **No se ha determinado el contenido de `~df71a2.tmp`** (FS01, entrada 94478, 18.432 bytes, creado y borrado entre 02:58:50 y 02:59:05). | Labs 20 y 23 | Hay una acción del atacante en FS01 sin explicar. |
| 4 | **No hay capturas de red ni registros de rclone.** El volumen enviado sale de SRUM y las carpetas, de la línea de órdenes de `rcl.exe`. | Labs 12 y 19 | La lista exacta de ficheros exfiltrados no puede comprobarse. |
| 5 | **FS01 se reinició dos veces** (04:32 y 04:51) antes de la intervención del CSIRT, y no se capturó su memoria (la máquina se suspendió a las 13:05; el fichero de memoria del hipervisor se conserva, pero no se ha analizado). | Registro de actuaciones (lab 1) | Se perdió el estado volátil de FS01. |
| 6 | **DC01 y PC-COMER02 tienen triaje, no imagen completa.** PC-COMER02, además, no audita la creación de procesos (4688). | Labs 3, 19 | Lo que no está en los targets de KAPE no se ha examinado. En PC-COMER02 la ejecución se deduce de Prefetch. |
| 7 | **Huellas de la respuesta:** inicio de sesión de lferrer el 04/11 07:52, análisis antivirus remoto de 09:15 a 09:22, sesiones de `adm-cibanez` en DC01 y PC-COMER02, pendrive del CSIRT. | Registro de actuaciones; labs 3, 9 | Generan artefactos que se han identificado y excluido del relato. |
| 8 | **`setupapi.dev.log` usa hora local.** Si se lee como UTC, adelanta una hora. | Labs 9 y 23 | Se ha convertido a UTC. Las horas USB vienen del registro. |
| 9 | **Solo se dispone del buzón de lferrer** (EV-06). | Lab 17 | No se ha comprobado si otros empleados recibieron el mismo correo. |

**Criterios:** las limitaciones 1 a 3 son las que destaca el libro (24.3) y deben estar. Una limitación sin su efecto sobre las conclusiones está a medias. No es una limitación «no se identificó a los autores»: está fuera del objeto.

---

**3. Tabla de evidencias.**

Fuentes: `L01_hashes_adquisicion.txt`, `L01_hashes_recepcion.txt` y `L01_registro_actuaciones.csv` (laboratorio 1).

| ID | Descripción | Origen | Adquisición (UTC, 04/11/2026) | Método | SHA-256 (adquisición) | Custodia |
| --- | --- | --- | --- | --- | --- | --- |
| EV-01 | Imagen del SSD NVMe de 64 GiB (`PC-CONTA03_disco.E01`) | PC-CONTA03 | 12:05-12:41 | FTK Imager 4.7.1.2 + bloqueador Tableau T7u. Testigo: T. Ruiz | `70deea3a958e0bc9b074ce50ee069a5e452a57ed548b9f94639f1e0b5b692ea1` | MRD-CSIRT-0047 |
| EV-02 | Memoria RAM, 16 GiB (`PC-CONTA03_memoria.raw`) | PC-CONTA03 | 11:20-11:31 | WinPmem 4.0 rc2. Testigo: T. Ruiz | `e3643fafafb65c2b37cdd1e3fcbedc457de99530cbffde35063f272c17a5b437` | MRD-CSIRT-0047 |
| EV-03 | Discos virtuales C: y D: (`FS01_discos.E01`) | FS01 | 13:10-14:02 | Exportación desde el hipervisor + FTK Imager 4.7.1. Testigo: C. Ibáñez | `edf6ae8f7a379b4aaf621de4459b41f09f39d28ab5be6e9525640bafa2605736` | MRD-CSIRT-0047 |
| EV-04 | Triaje en vivo (`DC01_triaje.vhdx`) | DC01 | 14:30-14:52 | KAPE 1.3.0.2, target KapeTriage | `3ccaa6ee8aec03b528cd8c6a6c7587438dff3ed7e77c3cd712a9223cc9a7a4a5` | MRD-CSIRT-0047 |
| EV-05 | Triaje en vivo (`PC-COMER02_triaje.vhdx`) | PC-COMER02 | 15:20-15:38 | KAPE 1.3.0.2, target KapeTriage | `0fdc849d2b5b8c00c8bf4a359edb037c3f8d33117cc88e772ee82efce92d0c83` | MRD-CSIRT-0047 → **sustituida, MRD-CSIRT-0048** |
| EV-06 | Buzón de lferrer (`lferrer_buzon.pst`) | Servidor de correo | 15:45-16:03 | Exportación eDiscovery, con autorización escrita de la DPO | `b7f02c7edc441b261776391cfe750540e14d5d1b1f7c95fbc0493d0bb72b5ebe` | MRD-CSIRT-0047 |
| EV-07 | Documentación de la adquisición (`documentacion_adquisicion.zip`) | CSIRT | 16:10-16:40 (hashes) | sha256sum (GNU coreutils 9.4) | `047794bb423fa771ddc0bc17fc2797a46a1d42b54d0c65f00c5b72f690ba8c5f` | MRD-CSIRT-0047 |

**Incidencia de custodia que debe constar:** en la recepción (17:38-17:58) el hash de `PC-COMER02_triaje.vhdx` fue `44a858928b0b87cc3550ef220d65602d1ddfa38299070d865900f191f266d265`, distinto del de adquisición. La copia a disco de entrega se había interrumpido a las 17:02. Se apartó la copia defectuosa sin analizarla y se entregó una nueva a las 18:40 con el precinto MRD-CSIRT-0048. Su hash coincide con el de adquisición. Ocultarlo sería el peor error del informe: la parte contraria lo encontraría en la documentación de custodia.

**Criterios:**
- Hash completo, no abreviado.
- Fecha y hora con zona horaria.
- Los hashes de los volcados de cada laboratorio no son evidencias. Van en el anexo C, referidos al MANIFIESTO de cada uno.

---

**4. Metodología y herramientas.**

**Normas:** UNE 197010:2015 (estructura), ISO/IEC 27037 (adquisición y preservación), 27041 (idoneidad de los métodos), 27042 (análisis e interpretación) y 27043 (proceso de investigación).

**Fases:**
1. Adquisición y verificación.
2. Análisis sobre copias de trabajo verificadas, en estaciones aisladas en UTC.
3. Correlación en una línea temporal única (lab 23).
4. Validación cruzada de cada hecho relevante con al menos dos fuentes independientes cuando existen.

La escala de certeza es la de la plantilla: comprobado, altamente probable, probable, posible y no determinable.

**Herramientas.** `L24_herramientas_y_versiones.csv` tiene 69 filas porque copia literalmente cada MANIFIESTO. Para el informe hay que **normalizarla**: una fila por herramienta y versión. Por ejemplo:
- «Volatility 3 2.7.0» y «Volatility 3 Framework 2.7.0» son la misma.
- `RECmd 2.0.0.0` aparece con varios lotes. El lote es un parámetro, no otra herramienta: se pone en la orden del anexo C.

Tabla normalizada esperada:

| Herramienta | Versión | Uso |
| --- | --- | --- |
| FTK Imager | 4.7.1.2 | Imágenes de disco (EV-01, EV-03) y exportación de ficheros |
| WinPmem (winpmem_mini_x64) | 4.0 rc2 | Memoria (EV-02) |
| KAPE | 1.3.0.2 | Triajes (EV-04, EV-05) y extracción de artefactos |
| Arsenal Image Mounter | 3.11.290 | Montaje de solo lectura |
| libewf (ewfinfo, ewfverify) | 20231119 | Verificación de imágenes |
| The Sleuth Kit (mmls, fsstat, blkls) | 4.12.1 | Particiones y sistema de ficheros |
| libvshadow (vshadowinfo, vshadowmount) | 20240504 | Instantáneas |
| PhotoRec | 7.2 | Recuperación por firmas |
| MFTECmd | 1.2.2.1 | $MFT y $J |
| LogFileParser | 2.0.0.52 | $LogFile |
| PECmd | 1.5.1.0 | Prefetch |
| LECmd / JLECmd | 1.5.0.0 | LNK y Jump Lists |
| RBCmd | 1.6.0.0 | Papelera |
| SBECmd | 2.1.0.0 | ShellBags |
| RECmd (lote Kroll_Batch.reb 2.12 y lotes propios) | 2.0.0.0 | Registro |
| Registry Explorer | 2.1.0.0 | Registro (revisión manual) |
| RegRipper | 4.0 | Registro |
| AmcacheParser | 1.5.2.0 | Amcache |
| AppCompatCacheParser | 1.5.0.0 | Shimcache |
| SrumECmd | 1.0.0.0 | SRUM |
| EvtxECmd (mapas 2024-10) | 1.5.0.0 | Registros de eventos |
| EVTXtract | 0.2.4 | Recuperación de eventos borrados |
| Hayabusa (reglas del 2026-11-09) | 3.6.0 | Detección sobre EVTX |
| Chainsaw (SigmaHQ r2025-06-02) | 2.10.1 | Detección sobre EVTX |
| autorunsc (Sysinternals) | 14.11 | Persistencias |
| PyWMIPersistenceFinder | commit de 2019 | Persistencia WMI |
| DB Browser for SQLite / sqlite3 | 3.13.1 / 3.46 | Navegadores |
| pffexport (libpff) | 20240414 | PST |
| Volatility 3 (símbolos ntkrnlmp 26100.7019) | 2.7.0 | Memoria |
| yara-python | 4.5.1 | Reglas YARA |
| GNU strings | 2.42 | Cadenas |
| hashcat | 6.2.6 | Prueba de robustez autorizada (DJ-2026-118) |
| Plaso (log2timeline, psort, pinfo) | 20240308 | Supertimeline |
| sha256sum (GNU coreutils) / Get-FileHash (PowerShell 7.4) | 9.4 / 7.4 | Hashes |

**Lo que hay que señalar al revisar el CSV:**
- La fila de la **estación de adquisición** está en hora local CET, no en UTC. Lo mismo ocurre con KAPE en vivo en DC01. Hay que decirlo en la metodología.
- Volatility aparece en dos estaciones: Windows (lab 11) y Linux (labs 21-22). Es correcto, pero debe constar.
- «Editor de texto (extracto manual)» (lab 9) no es una herramienta forense. Hay que justificarlo como extracto de un fichero ya verificado por hash.

---

**5. Análisis por fases.** Cada afirmación remite a un artefacto y a una evidencia. Este es el esqueleto mínimo que debe contener el borrador:

| Fase | Afirmación (redacción de informe) | Artefactos | Ev. | Lab |
| --- | --- | --- | --- | --- |
| Preparación | El 30/10 a las 12:10 se abrió en PC-CONTA03 una sesión RDP con la cuenta adm-jsoler desde 10.10.20.31 (PC-SIST01), que quedó desconectada a las 12:41 y no se cerró. | 4624 tipo 10, 4778/4779; sesión 2 en memoria | EV-01, EV-02 | 13, 21, 22 |
| Acceso inicial | El 02/11 a las 08:41:17 el buzón de lferrer recibió el mensaje «Liquidación de devoluciones octubre - FRA-2026-1187», enviado desde `facturacion@ediciones-atalaya.example` (dominio parecido al legítimo `edicionesatalaya.example`) a través de 203.0.113.45. | Cabeceras del PST | EV-06 | 17 |
| | A las 09:03:41 se visitó el enlace y a las 09:03:52 se descargó `FRA-2026-1187.zip` desde `atalaya-docs.example`. | History de Edge, Zone.Identifier | EV-01 | 16 |
| Ejecución | A las 09:05:20 se abrió `FRA-2026-1187.lnk`, que lanzó PowerShell codificado y descargó `s.ps1` de 198.51.100.23. | LNK, 4688, 4104, Prefetch | EV-01 | 4, 13, 14, 15 |
| Persistencia | A las 09:05:48 se creó `C:\ProgramData\EdgeUpdate\msedgeupdate.exe`, con marcas $SI alteradas a 2023-06-14 10:22:31, y a las 09:06:02 se registró su arranque en `Run\EdgeUpdateCore`. | $MFT ($SI frente a $FN), $J, NTUSER.DAT | EV-01 | 4, 5, 7, 18 |
| Credenciales | A las 10:15:33 se creó `C:\Users\Public\l.dmp` mediante `comsvcs.dll`, procedente de un volcado del proceso LSASS. El fichero ya no existía en la adquisición. | 4688 (rundll32), $MFT, $J | EV-01 | 4, 13 |
| Movimiento lateral | El 03/11 a las 01:12:33 se inició sesión RDP en FS01 con la cuenta adm-jsoler desde 10.10.20.53 (PC-CONTA03). | LSM 21, 4624 recuperado | EV-03 | 13, 20 |
| Privilegios | A las 01:31:10 se creó la cuenta `soporte.ti` y a las 01:31:25 se añadió a Domain Admins. | 4720, 4728 | EV-04 | 13 |
| Persistencia en servidores | 01:38:45, tarea `SysHealthCheck` en FS01. 01:44:12, PsExec de FS01 a DC01. 01:47:30, servicio `WinDefendSync` en DC01. | 106/110, 7045, Prefetch | EV-03, EV-04 | 18, 19 |
| Exfiltración | Entre 02:05:41 y 03:40:09 se ejecutó en PC-CONTA03 `rcl.exe` (rclone) con orden de copia de `Ediciones` y `Administracion` de FS01 a un servidor WebDAV. SRUM registra ≈4,70 GB enviados por ese proceso a 203.0.113.77. | 4688, Prefetch, BAM, SRUM | EV-01 | 10, 11, 12, 19 |
| Impacto | El 04/11 a las 02:30:05 se inició desde DC01 un despliegue por WinRM hacia FS01, PC-CONTA03 (02:33:08) y PC-COMER02 (02:35:41). En D: de FS01, 3.214 ficheros se renombraron con extensión `.tinta` entre 02:31:40 y 02:57:58. | 4648, WinRM, 4104, $J | EV-01, EV-03, EV-04, EV-05 | 5, 19 |
| Ocultación | A las 02:59:12 se vaciaron los registros Security y System de FS01. | 1102, 104, 4104 | EV-03 | 14, 20 |

**Criterios:**
- Ninguna fila dice «el atacante abrió», «Lucía hizo clic» o «Javier entró». Dicen «se abrió», «se inició sesión con la cuenta» o «el buzón recibió».
- La exfiltración está bien formulada: **lo comprobado** es la orden de copia y el volumen; el contenido exacto, no.

---

**6. Conclusiones.**

Corresponden a las del libro (24.3), con dos correcciones que el alumno debe detectar.

| P. | Conclusión | Certeza |
| --- | --- | --- |
| 1 | El acceso inicial se produjo mediante un correo que suplantaba a Grupo Editorial Atalaya, recibido en el buzón de lferrer el 02/11 a las 08:41:17. Contenía un enlace a un ZIP con un acceso directo malicioso, que se ejecutó en PC-CONTA03 a las 09:05:20 UTC (10:05:20 hora peninsular). | Comprobado |
| 2 | En PC-CONTA03 se volcó la memoria de LSASS cuando seguía abierta, desconectada desde el 30/10, una sesión de la cuenta adm-jsoler. Con esa cuenta se accedió a FS01 16 h 07 min después del acceso inicial. La prueba de robustez autorizada recuperó la contraseña de la cuenta en 11 minutos. Las circunstancias que lo facilitaron son la sesión administrativa sin cerrar en un puesto de usuario y la contraseña débil. | Altamente probable (el contenido del volcado no se conserva) |
| 3 | Comprometidos: PC-CONTA03, FS01 y DC01. PC-COMER02 solo recibió el despliegue del cifrado. No se ha podido examinar PC-SIST01. | Comprobado para los equipos analizados |
| 4 | Se enviaron ≈4,70 GB a 203.0.113.77 en dos ejecuciones de rclone (03/11 02:05:41-03:40:09). La orden de copia incluía las carpetas `Ediciones` (con el especial electoral de Atalaya) y `Administracion` de FS01. `Administracion` contiene las subcarpetas `Nominas` y `Bancos`, que se abrieron con la cuenta adm-jsoler a las 01:22, por lo que es probable que la información enviada incluya datos personales de empleados. `Planificacion` y `Clientes` no estaban en la orden de copia. | Comprobado (volumen, destino y carpetas de la orden). Altamente probable (contenido). Probable (datos personales) |
| 5 | El 04/11 a las 02:30:05 se desplegó `tr.exe` por WinRM desde DC01. En FS01, 3.214 ficheros se cifraron y renombraron a `.tinta` entre las 02:31:40 y las 02:57:58. | Comprobado |
| 6 | El mutex `Global\TR-7f3a91`, el equipo de origen de los LNK (`desktop-tr7a91k`, MAC 08:00:27:5e:1c:4a) y la infraestructura (198.51.100.23, `update-msedge-cdn.example`, 203.0.113.77) coinciden con los indicadores compartidos por las otras tres empresas a través del ISAC sectorial. | Comprobado (coincidencia técnica). La atribución corresponde a la investigación policial |
| 7 | Los 590 ficheros de `Planificacion\Electoral_08N` (rutas de siete provincias y albaranes) se cifraron el 04/11 entre las 02:49:22 y las 02:54:12. La carpeta se abrió con la cuenta adm-jsoler el 03/11. No hay indicios de modificación de su contenido antes del cifrado, y los albaranes en papel no se vieron afectados. | Comprobado (cifrado y acceso). La intención no puede determinarse con los artefactos |

**Las dos correcciones al libro:**
- **Pregunta 5:** el libro dice «entre las 02:31:07 y las 02:58:44». Esas horas son la llegada de `tr.exe` a FS01 y su borrado. El cifrado, visible en el $J como renombrados a `.tinta`, va de **02:31:40 a 02:57:58** (lab 5). En un informe, el rango tiene que ser el del hecho que se afirma.
- **Pregunta 4:** «comprobado (volumen)» es correcto. Pero lo que se comprueba es **la orden** de copia, no la lista de ficheros enviados. La pregunta de datos personales, que es la que interesa a la AEPD, solo llega a probable.
  - **Recomendación:** listar el contenido de `Administracion` en la copia del lunes 02/11 restaurada en FS02 (registro de actuaciones, 08:35), con autorización de la DPO. Así se concreta qué datos personales había.

**Pregunta 6:** los indicadores de las otras empresas **no están en EV-01 a EV-07**. Proceden del ISAC. El informe debe citar ese boletín como fuente de información externa, en el apartado 7, y decir que el perito no ha examinado las evidencias de las otras empresas.

---

**7. Resumen ejecutivo (modelo, una página).**

> **Qué pasó.** El lunes 2 de noviembre, una empleada de liquidaciones recibió un correo que imitaba a un cliente habitual, Grupo Editorial Atalaya. Al abrir el documento adjunto, su ordenador quedó bajo el control de un grupo que firma como «Tinta Roja».
>
> **Cómo avanzó.** En ese ordenador seguía abierta desde el 30 de octubre una sesión de un administrador de sistemas. Los atacantes obtuvieron de ella su contraseña, que era débil. En la madrugada del 3 de noviembre la usaron para entrar en el servidor de ficheros y en el servidor central. Allí se crearon una cuenta propia con todos los permisos.
>
> **Qué se llevaron.** Esa misma madrugada enviaron fuera unos 4,7 GB de las carpetas de Ediciones y de Administración. Ediciones incluye el especial electoral de Atalaya. Es probable que Administración incluya datos de nóminas y cuentas bancarias de empleados. Lo estamos confirmando para completar la notificación a la Agencia de Protección de Datos.
>
> **Qué dañaron.** En la madrugada del 4 de noviembre cifraron 3.214 ficheros del servidor de ficheros en 26 minutos, entre ellos las rutas de reparto de prensa y de papeletas. Después borraron los registros del servidor. A las 5:15, hora peninsular, el sistema de rutas ya no pudo generar las hojas de carga.
>
> **Por qué.** El ataque no buscaba dinero. Buscaba que la información no llegara a los quioscos en los días previos a unas elecciones, y de paso dejó sin rutas el reparto de veinticinco millones de papeletas. El especial de Atalaya llegó con retraso. Las papeletas llegaron a tiempo, gracias al trabajo manual de nuestro personal.
>
> **Qué se ha comprobado y qué no.** Los mismos indicios técnicos aparecen en otras tres empresas del sector atacadas la misma semana. Identificar a los autores corresponde a la policía. No se ha podido examinar el ordenador del administrador. Una parte de los registros del servidor se ha perdido.
>
> **Qué hacer.** Cerrar siempre las sesiones administrativas y no usar cuentas de administrador en puestos de usuario. Contraseñas robustas y doble factor para las cuentas con privilegios. Vigilar los envíos masivos de datos hacia fuera. Copias de seguridad aisladas, que fueron las que permitieron recuperar el lunes.

**Criterios:**
- Las cifras del resumen son las mismas que las de las conclusiones: 4,7 GB, 3.214 ficheros, 26 minutos (02:31:40-02:57:58).
- Las horas en peninsular están marcadas como tales.
- No aparece ninguna palabra técnica: ni LSASS, ni RDP, ni WinRM, ni rclone, ni Prefetch.
- No se nombra a Javier ni a Lucía: «una empleada» y «un administrador» son funciones, no imputaciones.

---

**8. Revisión: frases que deben detectarse y su corrección.**

| Frase del borrador | Problema | Corrección |
| --- | --- | --- |
| «Javier Soler inició sesión en FS01 a las 01:12» | Persona en lugar de cuenta. Además es falso: la conexión viene de PC-CONTA03 | «Se inició sesión en FS01 con la cuenta adm-jsoler desde 10.10.20.53» |
| «Lucía hizo clic en el enlace a las 09:03» | Persona; los artefactos muestran la cuenta y el equipo | «Desde la cuenta lferrer en PC-CONTA03 se visitó…» |
| «Lucía borró el ZIP para ocultarlo» | Persona e intención | «A las 09:12:30 el ZIP pasó a la Papelera de la cuenta lferrer» |
| «El atacante crackeó la contraseña» | No hay ningún artefacto de ello. La prueba de robustez es del CSIRT | «La contraseña pudo obtenerse del volcado. Su debilidad se comprobó en la prueba autorizada» |
| «El cifrado empezó a las 03:31» | Hora peninsular sin indicarlo | «02:31:40 UTC (03:31:40 hora peninsular)» |
| «Se exfiltraron 4,7 GB» / «4.704 MB» / «4,70 GB» | Tres formas de una cifra | Elegir una (≈4,70 GB) y usarla en todo el documento |
| «Se robaron los datos de clientes» | `Clientes` no estaba en la orden de copia | Eliminar |
| «PC-SIST01 está comprometido» | No se adquirió | «No determinable» |
| «Seguramente usaron la misma herramienta en Atalaya» | «Seguramente» sin fundamento | Citar la coincidencia de IOC y su fuente |

**El trabajador saliente no debe aparecer en el informe.** Basta con que el análisis de PC-COMER02 se limite al despliegue del cifrado.

---

**9. Nota interna sobre el hallazgo colateral (modelo).**

> **CONFIDENCIAL. Para:** Nuria Campos, Dirección Jurídica y DPO. **De:** CSIRT. **Fecha:** 27/11/2026. **Ref.:** DJ-2026-121, hallazgo ajeno al objeto.
>
> Durante el análisis de la evidencia EV-05 (triaje de PC-COMER02), realizado para el informe DJ-2026-121, se han observado artefactos que indican la conexión de un dispositivo de almacenamiento USB a ese equipo el 03/11/2026, entre las 16:22 y las 16:49 UTC, en la sesión de la cuenta asignada al usuario del equipo. Los artefactos sugieren que se accedió desde el dispositivo a ficheros con nombres relacionados con clientes y tarifas.
>
> Este hecho **no guarda relación con el incidente** objeto del informe y **no se incluye en él**. No se ha profundizado en su análisis ni se ha accedido al contenido de esos ficheros.
>
> Si la Dirección Jurídica considera oportuna una investigación, se propone:
> 1. un encargo específico, con valoración previa de la proporcionalidad y de los derechos del trabajador;
> 2. una cadena de custodia derivada a partir de EV-05, con su propio registro y hash;
> 3. un informe separado.
>
> Los artefactos y su ubicación en EV-05 se conservan a disposición de esta Dirección.

**Criterios:**
- No se nombra al trabajador. Basta con «la cuenta asignada al usuario del equipo».
- No se da el número de serie del dispositivo ni los nombres de los ficheros: están en la evidencia si se encarga.
- No se valora la conducta.
- Se propone el procedimiento, no la conclusión.

---

**Para profundizar: diez preguntas de la parte contraria y la línea de respuesta.**

1. **«El hash de PC-COMER02 no coincidía. ¿Cómo sabemos que las demás copias no se alteraron?»** Porque las otras seis coinciden en adquisición y en recepción. La de PC-COMER02 se apartó sin analizarla y se sustituyó por una copia cuyo hash sí coincide (MRD-CSIRT-0048).
2. **«¿Usted no estuvo en la adquisición de FS01? ¿La exportación del hipervisor altera el disco?»** La exportación lee los discos virtuales con la máquina suspendida, y el testigo firmó el registro. El hash se calculó en la adquisición.
3. **«Lucía Ferrer usó el equipo después del incidente. ¿No contaminó la prueba?»** Sí generó artefactos (07:52), igual que el antivirus (09:15). Están identificados y separados (limitación 7), y no afectan a los hechos del 02 y 03/11.
4. **«¿Cómo sabe que la contraseña salió del volcado de LSASS y no de otra parte?»** No lo sé con certeza; por eso la conclusión es «altamente probable». Se apoya en tres hechos: la sesión abierta en la memoria del equipo, el volcado y el uso posterior de la cuenta desde ese mismo equipo. La alternativa (PC-SIST01) no puede descartarse porque no se adquirió.
5. **«¿Puede afirmar qué ficheros concretos salieron?»** No. Afirmo la orden de copia, el volumen y el destino. La lista exacta no puede comprobarse sin los registros del servidor de destino.
6. **«Las herramientas que usa, ¿están validadas?»** Son de uso generalizado en la comunidad forense, y se han usado con versión documentada. Los resultados clave se han contrastado con dos herramientas o dos artefactos independientes (por ejemplo, Hayabusa y Chainsaw, o PECmd y la $MFT).
7. **«¿Por qué las horas en UTC si el juzgado está en Valencia?»** Porque los artefactos las guardan así y una sola referencia evita errores. Cada hora relevante lleva su equivalencia en hora peninsular.
8. **«Los registros de FS01 se borraron. ¿Qué parte de su relato sobre FS01 es reconstrucción?»** La recuperada con EVTXtract está señalada como tal. El resto descansa en el $J, las ShellBags, las tareas y los servicios, que no se borraron.
9. **«El mismo equipo que analiza trabaja para la víctima. ¿Es usted imparcial?»** Se declara en el apartado 1 (art. 335.2 LEC). La metodología y los volcados con hash (anexo C) permiten que un perito de la otra parte reproduzca cada conclusión.
10. **«¿Qué no sabe?»** Está en el apartado 5:
    - el contenido de `~df71a2.tmp`;
    - el estado de PC-SIST01;
    - la lista exacta de ficheros enviados;
    - la autoría.

El criterio para corregir el ejercicio en pareja es que cada respuesta remita al informe y no lo amplíe en la sala.

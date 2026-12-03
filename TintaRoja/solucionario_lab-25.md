# Solucionario · Laboratorio 25 · Caso final: Distribuidora Cantábrica de Prensa

Material: `lab-25.zip` (volcados CB-01 a CB-04, `MANIFIESTO.txt`, `SHA256SUMS.txt` y `CADENA_CUSTODIA.txt`), capítulo 25 y resultados del caso Meridiano. **No incluir este solucionario en el ZIP del alumno.**

Este laboratorio admite distintas metodologías, pero las conclusiones deben ser reproducibles a partir de los volcados. Lo que sigue son los hallazgos esperados, textos modelo y criterios para corregir. Todas las horas están en UTC; la hora peninsular de noviembre es UTC+1. Las evidencias son sintéticas y los esquemas de exportación, didácticos: no constituyen una pericia real.

---

**0. Comprobación previa y metodología.**

Desde el directorio extraído:

```bash
sha256sum -c SHA256SUMS.txt
```

Resultado esperado: **42 comprobaciones OK**, sobre 39 CSV y tres TXT. El ZIP contiene 43 ficheros, incluido el propio listado de hashes. El alumno debe conservar el resultado de la comprobación en su cuaderno.

El informe seguirá la estructura del capítulo 24: objeto, alcance, limitaciones, evidencias, metodología, análisis, conclusiones, resumen ejecutivo y anexos. Se utilizará la escala de certeza: comprobado, altamente probable, probable, posible y no determinable. El encargo comprende las doce preguntas del capítulo 25, no la identificación personal de los autores.

**Metodología esperada:** análisis sobre copias verificadas; revisión inicial de memoria; reconstrucción del vector de entrada; correlación de ejecución, persistencia, eventos y sistema de ficheros; análisis de red y exfiltración; supertimeline; validación cruzada. Como referencias metodológicas pueden emplearse las normas ISO/IEC 27037, 27041, 27042 y 27043 citadas en el laboratorio 24. No se debe declarar que se ejecutaron herramientas sobre imágenes originales ni inventar versiones: el manifiesto identifica las herramientas representadas, no ejecuciones reales.

---

**1. Integridad y cadena de custodia.**

Fuentes: `CADENA_CUSTODIA.txt`, `MANIFIESTO.txt`, `SHA256SUMS.txt` y `LEEME.txt`.

| ID | Origen | Evidencia representada | Adquisición UTC (04/11/2026) |
| --- | --- | --- | --- |
| CB-01 | CANT-TRAF07 | Disco del portátil Windows 11 | 11:00 (simulada) |
| CB-02 | CANT-TRAF07 | Memoria RAM | 10:05 (enunciado) |
| CB-03 | CANT-FS1 | Disco del servidor Windows Server 2019 | 12:00 (simulada) |
| CB-04 | CANT-DC1 | Triaje KAPE del controlador de dominio | 13:00 (simulada) |

La entrega al CSIRT consta el 30/11, con precintos descritos como intactos. Se identifica a Irene Salas como receptora, pero faltan identidades individualizadas y firmas de adquisición, hashes originales y documentación detallada de los traslados. No hay imágenes originales que verificar.

| Limitación | Efecto sobre las conclusiones |
| --- | --- |
| No hay hashes originales ni firmas de adquisición | La integridad de los CSV no acredita la cadena de custodia de los soportes originales. |
| No hay adquisiciones posteriores a la intervención | No puede verificarse la erradicación. |
| No hay RAM del servidor ni imagen completa del DC | No se puede descartar actividad adicional o persistencias no recogidas. |
| Security de FS1 vaciado | Reconstrucción parcial mediante eventos reenviados y artefactos independientes. |
| No se incluyen binarios, paquetes de red ni contenido de archivos | No se puede validar YARA, algoritmo de cifrado ni lista exacta de información recibida fuera. |
| Exportaciones simplificadas | No reproducen todas las propiedades de los formatos nativos; las ausencias no prueban inexistencia. |

**Criterios:** distinguir hashes del paquete, hashes de indicadores y hashes de evidencias originales. No inventar una discrepancia de hash de adquisición como en Meridiano. La integridad de los volcados es comprobada; la cadena original, incompleta.

---

**2. Acceso inicial.**

| Hora UTC (02/11) | Hecho | Fuente (CB-01 salvo indicación) |
| --- | --- | --- |
| 08:08:00 | Correo «Tarifas noviembre», de `tarifas@proveedor-prensa.example`, dirigido a egomez; enlace a `https://tarifas-prensa.example/noviembre` | `L25_CB01_Mail.csv` |
| 08:11:50 | Visita al enlace | `L25_CB01_BrowserHistory.csv` |
| 08:12:03 | Descarga de `Tarifas_Noviembre.zip` | `L25_CB01_Downloads.csv`, MFT |
| 08:13:59 | Creación de `Tarifas.exe` bajo Downloads | MFT, LECmd |
| **08:14:22** | Ejecución de `Tarifas.exe`, PID 4420, padre explorer.exe | EvtxECmd 4688, LECmd, CB-02 PsScan |
| 08:14:28 | Creación y ejecución de `C:\ProgramData\TrafficSync\syncagent.exe`, PID 4832, hijo de Tarifas.exe | 4688, MFT, PECmd, CB-02 PsList/PsScan |

**La memoria confirma:** `syncagent.exe` sigue presente en la adquisición de las 10:05 del 04/11; PID 4832, PPID 4420. `Tarifas.exe` aparece terminado en PsScan. NetScan muestra una conexión establecida de `10.30.12.77:51022` a `203.0.113.91:443`, creada a las 09:59 del 04/11. Malfind identifica una región privada PAGE_EXECUTE_READWRITE; es un indicio que no demuestra por sí solo inyección en otro proceso.

**Comparación con Meridiano:** ambos comienzan con un correo comercial y una descarga ZIP; en Cantábrica se ejecuta directamente un EXE, frente al LNK que lanzó PowerShell en Meridiano. No confundir el artefacto `Tarifas.lnk` de LECmd con un LNK malicioso distribuido en el ZIP: apunta al ejecutable y refleja actividad del sistema.

**Criterios:** el acceso inicial operativo se fecha en la primera ejecución, no en la recepción del correo. No se atribuye el clic a una persona física. La descarga registra 183.204 bytes, mientras que la MFT asigna 300.000 al ZIP: discrepancia del conjunto sintético que debe documentarse, sin forzar una reconciliación.

---

**3. Persistencia.**

| Equipo | Mecanismo | Registro | Confirmación |
| --- | --- | --- | --- |
| CANT-TRAF07 | Tarea `\TrafficSync\RouteRefresh` | 02/11 08:15:01 | Evento 106, TaskDefinition, RECmd TaskCache |
| CANT-FS1 | Servicio `RouteCache` | 03/11 00:53:14 | 7045, RECmd, MFT, 7036 |
| Dominio | Cuenta `svc_rutas` | 03/11 01:06:00; grupo privilegiado 01:06:18 | 4720, 4728, AD_accounts |

- **Tarea:** desencadenador Logon, acción `C:\ProgramData\TrafficSync\syncagent.exe`, autor y contexto `CANTABRICA\egomez`, Hidden=false. Identificador TaskCache `{B45A9E12-7D23-4B10-9912-000000000025}`.
- **Servicio:** `C:\ProgramData\RouteCache\cachehost.exe`, Start=2 (automático), LocalSystem según 7045. Arranque a las 00:54:01 del 03/11; nuevo estado running a las 04:12 del 04/11.
- **Cuenta:** `svc_rutas` figura habilitada y miembro de Domain Admins en el triaje anterior a la recuperación.
- **WMI:** en el portátil solo consta la vinculación SCM Event Log Filter / SCM Event Log Consumer. No hay evidencia equivalente exhaustiva en los servidores. OneDrive en las claves Run no es un hallazgo malicioso por sí mismo.

**¿Siguen activos?** No determinable. Borrar un ejecutable no elimina necesariamente su tarea; restaurar una copia no garantiza que el servicio no esté presente; cambiar contraseñas no elimina una cuenta de dominio creada por terceros. Son riesgos pendientes de verificación, no hechos comprobados después de la recuperación.

---

**4. Cuentas y credenciales.**

| Hora UTC (03/11) | Hallazgo | Fuente |
| --- | --- | --- |
| 00:40:00 | Sesión RDP (4624 tipo 10) con `adm-mrivas` en CANT-TRAF07 desde 10.30.5.12 | CB-01 EvtxECmd |
| 00:42:11 | Acceso de syncagent.exe a LSASS, Sysmon 10, GrantedAccess=0x1010 | CB-01 EvtxECmd |
| 00:53:10 | Sesión de red tipo 3 con adm-mrivas en FS1 desde 10.30.12.77 | CB-03 ForwardedEvents |
| 01:05:10 | Sesión tipo 3 con adm-mrivas en DC1 desde 10.30.1.20 | CB-04 EvtxECmd |
| 01:06:00 | Creación de svc_rutas por adm-mrivas | CB-04 4720 |
| 01:06:18 | Incorporación de svc_rutas a Domain Admins | CB-04 4728, AD_accounts |

`0x1010` incluye permisos de lectura de memoria y consulta limitada del proceso. La secuencia permite sostener como altamente probable la obtención o abuso de material de autenticación de adm-mrivas a través de LSASS. No prueba la extracción de una contraseña concreta, un volcado a disco, el uso de Mimikatz, pass-the-hash ni el crackeo de una contraseña. No hay prueba de robustez en este caso.

La cuenta egomez contextualiza la ejecución inicial; adm-mrivas ya era administradora del dominio; svc_rutas es la nueva cuenta privilegiada. No hay evidencia de participación consciente de sus titulares.

---

**5. Movimiento lateral.**

| Salto | Hora UTC (03/11) | Evidencia | Interpretación |
| --- | --- | --- | --- |
| 10.30.5.12 → CANT-TRAF07 | 00:40:00 | 4624 tipo 10 | Sesión administrativa previa al acceso a LSASS; no atribuir automáticamente al atacante |
| CANT-TRAF07 (10.30.12.77) → CANT-FS1 | 00:53:10 | 4624 tipo 3 reenviado | Acceso con adm-mrivas |
| CANT-FS1 | 00:53:13–00:54:01 | MFT, 7045, 7036 | Implantación de servicio; compatible con ejecución remota mediante servicios |
| 10.30.1.20 → CANT-DC1 | 01:05:10 | 4624 tipo 3 | Acceso con adm-mrivas; origen compatible con FS1, pendiente de verificar inventario IP |
| CANT-DC1 | 01:06:00–01:06:18 | 4720/4728 | Control administrativo del dominio y cuenta propia |

**Criterios:** la ruta portátil → servidor → dominio es la hipótesis principal. El último origen IP está registrado, pero no se proporciona un inventario que confirme inequívocamente su nombre de host. Tipo 3 significa inicio de sesión de red, no demuestra RDP ni una herramienta concreta (PsExec, WMI o WinRM). No inventar mecanismos de despliegue no registrados.

---

**6. Exfiltración.**

Fuentes: `L25_CB03_ForwardedEvents.csv`, `L25_CB03_ArchiveListing.csv`, `L25_CB03_TransferLog.csv`, `L25_CB03_SRUM.csv`, MFT y USN de CB-03.

| Hora UTC (03/11) | Hecho |
| --- | --- |
| 22:12:04 | Ejecución de pack.exe bajo svc_rutas, con cachehost.exe como padre; orden de empaquetar D:\Shares\Rutas |
| 22:35:00 | Creación de `C:\ProgramData\RouteCache\routes.7z` |
| 22:40:10 | Ejecución de transfer.exe y comienzo de transferencia |
| 23:00:00 | Transferencia SUCCESS a 203.0.113.91; SRUM registra 524.288.000 bytes enviados y 12.020 recibidos |
| 23:02:00 | Borrado del archivo comprimido |

El listado del archivo recoge 1.200 ficheros procedentes de `D:\Shares\Rutas`. Tamaño: **524.288.000 bytes = 500 MiB = 524,288 MB decimales**. Ventana de transferencia: 19 min 50 s. La MFT conserva la entrada 9001 con InUse=False.

**Conclusión:** transferencia saliente comprobada dentro del conjunto didáctico, con destino y volumen corroborados. El contenido exacto, su recepción íntegra por un tercero y la presencia de datos personales no son verificables sin el archivo original, registros de destino u otras evidencias. No equiparar automáticamente los 1.200 archivos del comprimido con los 1.200 afectados después por el cifrado: falta una lista nominal.

---

**7. Cifrado e impacto.**

Fuente principal: `L25_CB03_MFTECmd_USN.csv`.

| Indicador | Resultado |
| --- | --- |
| Primer renombrado/sobrescritura a .tinta | 04/11 04:13:00.000 |
| Último | 04/11 04:16:59.800 |
| Entradas afectadas | 1.200 (EntryNumber 10000–11199) |
| Razones USN | RENAME_NEW_NAME, DATA_OVERWRITE, CLOSE |
| Ubicación | D:\Shares\Rutas y subdirectorios |
| Nota | `LEEME_TINTA.txt`, 04:17:00, entrada 9002 |
| Duración | 3 min 59,8 s |

El servicio RouteCache figura running a las 04:12, un minuto antes del impacto. Es una correlación temporal compatible con su participación, no prueba de que ese proceso realizara el cifrado. No se proporciona un evento de creación del proceso cifrador ni su binario. El algoritmo y la técnica exacta de despliegue son no determinables. El enunciado aporta la interrupción del reparto durante dos días.

**Criterios:** contar entradas únicas, no líneas arbitrarias de Plaso. El renombrado y sobrescritura masivos, la nota y el relato sostienen la conclusión de ransomware; no prueban criptográficamente el cifrado de cada archivo. No confundir el último renombrado con la creación posterior de la nota.

---

**8. Antiforense e intervención externa.**

- 03/11 23:02:00: borrado de routes.7z; USN FILE_DELETE y MFT InUse=False. Su intención de ocultación es probable, no demostrada.
- 04/11 04:10:00: evento 1102 de FS1 con svc_rutas. Confirma el vaciado del registro Security, anterior al cifrado. No afirmar que también se borró System.
- Los eventos reenviados preservan la sesión de red y los procesos de empaquetado y transferencia. Hayabusa deriva de los eventos y no constituye una fuente independiente.
- La empresa externa eliminó un ejecutable del portátil la tarde del 04/11, después de adquirir disco y memoria; restauró FS1 el 05/11 después de adquirir su disco. El alcance del cambio de contraseñas no consta.
- No se puede concluir que el tercero eliminara evidencias originales ya adquiridas, ni verificar el estado posterior de los equipos.

**Criterios:** separar acciones del incidente, acciones de recuperación y artefactos de actividad normal. No hay evidencia suficiente de timestomping, borrado seguro o eliminación de instantáneas.

---

**9. Indicadores para el ISAC.**

| Tipo | Indicador | Fuente / observación |
| --- | --- | --- |
| Dominio | tarifas-prensa.example | CB-01 correo y navegador |
| Correo | tarifas@proveedor-prensa.example | CB-01 Mail |
| IP | 203.0.113.91 | CB-02 NetScan y CB-03 TransferLog |
| Fichero | Tarifas_Noviembre.zip | CB-01 MFT |
| Fichero | Tarifas.exe | CB-01 MFT y CB-02 PsScan |
| Fichero | syncagent.exe | CB-01 MFT, Amcache, PECmd; CB-02 |
| Fichero | cachehost.exe | CB-03 MFT, PECmd |
| Fichero | pack.exe / transfer.exe | CB-03 ForwardedEvents |
| Mutex | `\BaseNamedObjects\TR-7A91K` | CB-02 Handles |
| Cadena | desktop-tr7a91k | CB-02 Strings |
| User-Agent observado como cadena | Mozilla/5.0 (Windows NT 10.0; Win64; x64) TrafficSync/1.0 | CB-02 Strings; no captura HTTP |
| Persistencia | TrafficSync\RouteRefresh / RouteCache | CB-01 / CB-03 |
| Cuenta | svc_rutas | CB-04; indicador contextual, no IOC universal |
| Impacto | .tinta / LEEME_TINTA.txt | CB-03 USN/MFT |

**Hashes SHA-256 de indicadores (sintéticos):**

| Fichero | SHA-256 |
| --- | --- |
| Tarifas_Noviembre.zip | `ea6fa90e0a806a358d2edb2125dd052505a841e9c5709fd2addc43b2d2eeaab6` |
| Tarifas.exe | `0f0dd376d0f350b7e96fb9dbb98854482a56902dba835f1d864b9c7a347ffee5` |
| syncagent.exe | `969f7a6620bfba8f1d26ec3b5c7b765da4716c037b0ccd880943c09a49ab595f` |
| cachehost.exe | `e68b7815a23708d03ffe8ea70ce4b006211d5c3a18e1cc931a9808fbce3c0c5e` |

**Comparación:** desktop-tr7a91k coincide literalmente con Meridiano; la extensión .tinta es común. El mutex de Meridiano (`Global\TR-7f3a91`) no coincide literalmente con el de Cantábrica, aunque comparte patrón. El capítulo afirma coincidencias de mutex y agente de usuario según el ISAC: el ZIP no permite confirmar esa afirmación exacta; el User-Agent de Meridiano no consta en el solucionario 24. La infraestructura IP y los nombres de persistencia cambian. Una coincidencia técnica no identifica a una persona ni prueba por sí sola autoría común.

**Regla YARA candidata (no validada):**

```yara
rule TintaRoja_Cantabrica_Memoria_Candidata
{
    meta:
        description = "Indicadores didacticos de memoria CB-02"
        status = "experimental, sin validacion sobre binarios"
    strings:
        $host = "desktop-tr7a91k" ascii wide nocase
        $mutex = "TR-7A91K" ascii wide nocase
        $ua = "TrafficSync/1.0" ascii wide
    condition:
        all of them
}
```

Debe probarse contra volcados reales de memoria y muestras benignas antes de desplegarla. No se exige cabecera PE a una región de memoria. El patrón del mutex puede coincidir parcialmente con la cadena de host, por lo que no son indicadores independientes. Las IP pertenecen a rangos reservados para documentación y los dominios son .example: no desplegar bloqueos reales a partir del laboratorio.

---

**10. Métricas y comparación.**

Se define el inicio como primera ejecución maliciosa; el final de permanencia observado antes del impacto como primer renombrado a .tinta; el acceso administrativo como primera utilización observada de una cuenta ya privilegiada en un destino lateral; el control consolidado como incorporación de una nueva cuenta a Domain Admins.

| Métrica | Cantábrica | Meridiano (solucionario 24) |
| --- | --- | --- |
| Ejecución inicial | 02/11 08:14:22 | 02/11 09:05:20 |
| Hasta primer salto con cuenta privilegiada | 16 h 38 min 48 s | 16 h 07 min 13 s |
| Hasta acceso observado en DC | 16 h 50 min 48 s | No consta hora de inicio de sesión equivalente en el solucionario 24 |
| Hasta cuenta propia en Domain Admins | 16 h 51 min 56 s | 16 h 26 min 05 s |
| Hasta primer cifrado | 43 h 58 min 38 s | 41 h 26 min 20 s |
| Ficheros afectados | 1.200 | 3.214 |
| Duración impacto | 3 min 59,8 s | 26 min 18 s |
| Volumen saliente | 500 MiB | ≈4,70 GB |

La persistencia de syncagent.exe se observa hasta la adquisición de RAM: **49 h 50 min 38 s** desde el acceso inicial. No se conoce el instante efectivo de erradicación, por lo que no debe presentarse como permanencia total. La hora exacta de detección humana tampoco consta y no permite calcular MTTD ni MTTR precisos.

**Criterios:** comparar métricas con el mismo punto de inicio y final. Cantábrica tardó 25 min 51 s más en consolidar la cuenta privilegiada y 2 h 32 min 18 s más en llegar al impacto.

---

**11. Hallazgo colateral.**

En CB-01, `L25_CB01_EvtxECmd.csv`:

- 01/11 11:09:00: Defender 1116, detección `PUA:Win32/BundleInstaller`, ruta `C:\Users\egomez\Downloads\freeconverter.exe`.
- 01/11 11:09:02: Defender 1117, Quarantine, Success.

Es anterior al vector de entrada reconstruido. No existen elementos suficientes para relacionarlo con Tinta Roja. La cuarentena exitosa no prueba por sí misma ausencia de efectos anteriores.

> **CONFIDENCIAL. Para:** Dirección de Cantábrica y responsable de seguridad. Durante el análisis de CB-01 se ha observado una detección de software potencialmente no deseado el 01/11/2026, con una acción de cuarentena registrada como satisfactoria. No se ha establecido relación con el incidente objeto del informe. Se recomienda conservar los registros y valorar una revisión separada si procede.

**Criterios:** no convertir una PUA en el vector inicial por aparecer antes en la timeline. No imputar conducta a la empleada. Mantener el hallazgo en una nota separada o delimitarlo expresamente como ajeno al objeto.

---

**12. Cinco recomendaciones priorizadas.**

| Prioridad | Medida | Hallazgo que la justifica | Verificación de cierre |
| --- | --- | --- | --- |
| 1 | Contener y verificar erradicación: revisar tarea, servicio y binarios; reconstruir sistemas comprometidos cuando proceda | Persistencias y ausencia de adquisición posterior | Triaje posterior, búsqueda de IOC y validación de sistemas restaurados |
| 2 | Recuperar control del dominio: deshabilitar cuenta no autorizada, revisar privilegios, rotar secretos y evaluar recuperación de AD y doble rotación de krbtgt con replicación verificada | Acceso de adm-mrivas y alta de svc_rutas | Inventario de cuentas, sesiones y cambios; verificación de replicación |
| 3 | Segmentar red y separar administración de puestos de usuario; MFA, mínimo privilegio y estaciones administrativas dedicadas | Red plana y sesión privilegiada en portátil | Pruebas de accesos laterales y revisión de políticas |
| 4 | Centralizar eventos, proteger su retención y detectar accesos a LSASS, nuevas tareas/servicios/cuentas y transferencias anómalas | Sysmon 10, 106, 7045, 4720/4728, 1102 y exfiltración | Pruebas de detección, alertado y conservación remota |
| 5 | Reforzar correo, control de aplicaciones y copias aisladas; ensayar recuperación del reparto | ZIP/EXE inicial y cifrado masivo | Simulacro de phishing, bloqueo de ejecutables no autorizados y prueba de restauración |

Antes de cualquier modificación deben preservarse los artefactos necesarios. La recuperación de dominio requiere un plan específico, no una rotación indiscriminada de secretos. Evaluar con dirección jurídica y DPO la posible exposición de datos personales sin darla por confirmada.

---

**13. Línea temporal consolidada (modelo).**

| Fecha | Hora UTC | Equipo | Hallazgo | Fuente |
| --- | --- | --- | --- | --- |
| 02/11 | 08:08:00 | CANT-TRAF07 | Correo con enlace | CB-01 Mail |
| 02/11 | 08:11:50 | CANT-TRAF07 | Visita | CB-01 BrowserHistory |
| 02/11 | 08:12:03 | CANT-TRAF07 | Descarga ZIP | CB-01 Downloads |
| 02/11 | 08:13:59 | CANT-TRAF07 | Creación EXE | CB-01 MFT |
| 02/11 | 08:14:22 | CANT-TRAF07 | Ejecución Tarifas.exe | CB-01 4688; CB-02 PsScan |
| 02/11 | 08:14:28 | CANT-TRAF07 | Ejecución syncagent.exe | CB-01 4688; CB-02 PsList |
| 02/11 | 08:15:01 | CANT-TRAF07 | Tarea RouteRefresh | CB-01 106/RECmd |
| 03/11 | 00:40:00 | CANT-TRAF07 | Sesión adm-mrivas | CB-01 4624 |
| 03/11 | 00:42:11 | CANT-TRAF07 | Acceso a LSASS | CB-01 Sysmon 10 |
| 03/11 | 00:53:10 | CANT-FS1 | Sesión de red | CB-03 ForwardedEvents |
| 03/11 | 00:53:13 | CANT-FS1 | Creación cachehost.exe | CB-03 MFT |
| 03/11 | 00:53:14 | CANT-FS1 | Servicio RouteCache | CB-03 7045/RECmd |
| 03/11 | 00:54:01 | CANT-FS1 | Servicio running | CB-03 7036 |
| 03/11 | 01:05:10 | CANT-DC1 | Sesión adm-mrivas | CB-04 4624 |
| 03/11 | 01:06:00 | CANT-DC1 | Alta svc_rutas | CB-04 4720 |
| 03/11 | 01:06:18 | CANT-DC1 | Alta en Domain Admins | CB-04 4728 |
| 03/11 | 22:12:04 | CANT-FS1 | Empaquetado | CB-03 ForwardedEvents |
| 03/11 | 22:35:00 | CANT-FS1 | Creación routes.7z | CB-03 MFT/USN |
| 03/11 | 22:40:10 | CANT-FS1 | Inicio transferencia | CB-03 TransferLog |
| 03/11 | 23:00:00 | CANT-FS1 | Fin transferencia | CB-03 SRUM/TransferLog |
| 03/11 | 23:02:00 | CANT-FS1 | Borrado comprimido | CB-03 USN |
| 04/11 | 04:10:00 | CANT-FS1 | Vaciado Security | CB-03 1102 |
| 04/11 | 04:12:00 | CANT-FS1 | RouteCache running | CB-03 7036 |
| 04/11 | 04:13:00 | CANT-FS1 | Inicio impacto | CB-03 USN |
| 04/11 | 04:16:59.800 | CANT-FS1 | Último renombrado | CB-03 USN |
| 04/11 | 04:17:00 | CANT-FS1 | Nota .tinta | CB-03 MFT/USN |
| 04/11 | 09:59:00 | CANT-TRAF07 | Conexión externa | CB-02 NetScan |
| 04/11 | 10:05:00 | CANT-TRAF07 | Adquisición RAM | Custodia |
| 04/11 | Tarde | CANT-TRAF07 | Eliminación de ejecutable por tercero | Custodia/enunciado |
| 05/11 | Sin hora | CANT-FS1 | Restauración | Custodia/enunciado |

La timeline Plaso, pese al nombre `L25_CB01_Plaso.csv`, agrega registros de varios equipos. Se debe atender a hostname y source. Es una fuente derivada: no contar una fila de Plaso como corroboración independiente del CSV del que procede.

---

**14. Conclusiones y resumen ejecutivo (modelo).**

| Pregunta | Certeza esperada |
| --- | --- |
| 1 | Integridad del paquete comprobada; custodia original incompleta |
| 2 | Secuencia de correo, descarga y ejecución comprobada |
| 3 | Tres mecanismos previos a recuperación comprobados; estado posterior no determinable |
| 4 | Uso y creación de cuentas comprobados; origen LSASS altamente probable |
| 5 | Accesos de red comprobados; técnica concreta y último origen nominal no determinables |
| 6 | Transferencia y volumen comprobados; contenido exacto no determinable |
| 7 | Renombrado/sobrescritura comprobados; mecanismo exacto de cifrado no determinable |
| 8 | Borrados registrados comprobados; intención y efectos posteriores parcialmente determinables |
| 9 | Coincidencias parciales comprobadas; atribución no determinable |
| 10 | Intervalos entre hechos observados comprobados; permanencia total no determinable |
| 11 | PUA comprobada; sin vínculo demostrado |
| 12 | Recomendaciones justificadas, sujetas a verificación posterior |

> **Qué pasó.** El 2 de noviembre, un correo sobre tarifas de prensa condujo a la descarga y ejecución de un programa no autorizado en un portátil del departamento de tráfico.
>
> **Cómo avanzó.** Durante la madrugada siguiente se observó actividad compatible con el robo de credenciales de administración. Se accedió a los servidores y se creó una cuenta con privilegios sobre el dominio.
>
> **Qué salió.** La noche del 3 de noviembre se transfirió un archivo comprimido de 500 MiB asociado a las rutas de reparto. No se ha determinado la lista exacta de datos enviados.
>
> **Qué se dañó.** El 4 de noviembre, a las 05:13 hora peninsular, comenzaron las modificaciones masivas de 1.200 archivos del servidor. El reparto quedó interrumpido dos días, según la empresa.
>
> **Qué falta.** La documentación de custodia original es incompleta y no hay comprobaciones posteriores a la restauración. Existen coincidencias técnicas con Meridiano, pero no permiten identificar a los autores.
>
> **Qué hacer.** Verificar que la intrusión ha terminado, recuperar el control de las cuentas administrativas, separar los sistemas, mejorar la vigilancia y probar regularmente las copias de seguridad.

---

**15. Cuaderno de análisis: comprobaciones reproducibles.**

Ejemplos sobre los CSV entregados, no sobre imágenes originales. Registrar fecha real de ejecución, herramienta y versión utilizadas por el alumno, resultado e interpretación.

```powershell
Import-Csv .\L25_CB01_EvtxECmd.csv | Where-Object { $_.Payload -match 'Tarifas|syncagent|adm-mrivas|RouteRefresh' }
Import-Csv .\L25_CB04_EvtxECmd.csv | Where-Object { $_.EventId -in '4720','4728' }
$r = Import-Csv .\L25_CB03_MFTECmd_USN.csv | Where-Object { $_.FullPath -like '*.tinta' -and $_.UpdateReasons -match 'RENAME_NEW_NAME' } | Sort-Object UpdateTimestamp
($r | Select-Object -ExpandProperty EntryNumber -Unique | Measure-Object).Count
$r | Select-Object -First 1
$r | Select-Object -Last 1
Import-Csv .\L25_CB03_SRUM.csv | Where-Object { $_.Application -eq 'transfer.exe' }
```

Resultados: 1.200 entradas únicas, extremos temporales indicados en el apartado 7 y 524.288.000 bytes enviados por transfer.exe. El cuaderno debe incluir hipótesis descartadas y limitaciones, no solo comandos exitosos.

---

**16. Rúbrica de evaluación propuesta (100 puntos).**

| Pregunta | Puntos | Hallazgo imprescindible |
| --- | ---: | --- |
| 1 | 8 | 42 hashes OK y custodia incompleta |
| 2 | 12 | Cadena correo–ZIP–EXE–syncagent, diferencia con Meridiano |
| 3 | 10 | Tarea, servicio, cuenta; estado posterior desconocido |
| 4 | 10 | Tres cuentas, acceso LSASS y certeza proporcionada |
| 5 | 10 | Correlación de saltos por origen/destino sin inventar protocolos |
| 6 | 10 | 500 MiB, destino, intervalo y límites del contenido |
| 7 | 10 | 1.200 entradas, ventana exacta y límite de atribución técnica |
| 8 | 8 | 1102, borrado del archivo y recuperación posterior |
| 9 | 7 | IOC contextualizados, discrepancias y regla no validada |
| 10 | 6 | Métricas reproducibles y comparables |
| 11 | 4 | PUA separada del incidente |
| 12 | 5 | Cinco medidas justificadas y verificables |
| **Total** | **100** | |

Valorar en cada apartado tanto la conclusión como su fuente y grado de certeza. Otorgar crédito parcial a hallazgos correctos sin corroboración completa. No otorgar puntos a afirmaciones inventadas. La entrega debe incluir informe, timeline, paquete IOC y cuaderno. La rúbrica es una propuesta docente de este solucionario, no una transcripción de una rúbrica preexistente del anexo E.

---

**Para profundizar: preguntas de revisión y línea de respuesta.**

1. **¿Por qué no puede validar la custodia original?** Porque solo se dispone de hashes de exportaciones y documentación incompleta de adquisición.
2. **¿El usuario abrió conscientemente malware?** Se observa ejecución en su contexto, no su intención ni identidad física.
3. **¿Se robó la contraseña de adm-mrivas?** Es una hipótesis altamente probable por la secuencia LSASS–sesión lateral, no una recuperación comprobada del secreto.
4. **¿Se usó PsExec?** No hay evidencia suficiente para identificar esa herramienta.
5. **¿Los 1.200 archivos transferidos son los mismos que los cifrados?** No se dispone de una lista nominal que permita compararlos.
6. **¿Está limpio el dominio?** No se dispone de adquisición posterior.
7. **¿El mutex coincide exactamente con Meridiano?** No; comparte patrón, pero los valores literales difieren.
8. **¿La regla YARA funciona?** Es candidata; no se ha ensayado sobre muestras reales.
9. **¿Por qué hay actividad de fondo extraña?** El conjunto es sintético; deben evitarse inferencias a partir de rutas genéricas o metadatos incoherentes y documentarse las anomalías relevantes.
10. **¿Qué no sabe?** Autoría, secretos efectivamente extraídos, herramienta exacta de movimiento lateral, algoritmo de cifrado, contenido íntegro transferido y estado posterior a la recuperación.

El criterio final es que el alumno pueda reproducir los hallazgos y defender las limitaciones sin ampliar sus conclusiones más allá de las fuentes disponibles.

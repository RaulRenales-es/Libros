# Solucionario · Laboratorio 3 (no incluir en lab-03.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK en los siete ficheros. El SHA-256 de cada volcado coincide con el de MANIFIESTO.txt.

**1. Orden de volatilidad**, de más a menos volátil:
1. **Conexiones de red activas.** Cambian en segundos y desaparecen al cerrarse la conexión o al apagar.
2. **Memoria RAM.** Se pierde al apagar y cambia continuamente mientras el equipo funciona.
3. **Triaje de artefactos.** Está en disco, pero el sistema encendido los sigue modificando: registros de eventos que rotan, Prefetch, USN, colmenas.
4. **Imagen de disco.** Es lo más estable. Con el equipo apagado no cambia.

Las conexiones se recogen primero con `netstat` porque es un instante. Además, la memoria también las contiene (`windows.netscan`, capítulo 21).

**2. Estado previo.**
- **Hora del sistema:** 12:15:06 en hora local, que son 11:15:06 UTC. La zona horaria es Romance Standard Time (CET, UTC+1).
- **Desviación:** +2 s respecto a la referencia del móvil (12:15:04). Hay que aplicarla a todo lo que registre el reloj del equipo, incluido el Prefetch de la pregunta 6.
- **Usuarios con sesión:**
  - `lferrer`, activa en la consola desde las 8:52 locales (07:52 UTC).
  - **`adm-jsoler`, sesión desconectada (Desc.) desde el 30/10 a las 13:10 locales (12:10 UTC), inactiva 4 días y 22 h.** Es una cuenta de administrador del dominio con una sesión olvidada en el equipo del paciente cero. Es la pista que explica el robo de credenciales (capítulos 13 y 22).
- **Privilegios:** `whoami /groups` muestra que `lferrer` es miembro de Administradores locales y que la consola se ejecutó con integridad alta. La usuaria es administradora de su propio equipo, otra debilidad que irá al informe.
- **BitLocker:** desactivado (Totalmente descifrado, 0,0 %). Se puede apagar sin riesgo de perder el acceso al disco.
- **Conexiones que llaman la atención:**
  - `10.10.20.53:50122 → 198.51.100.23:443`, ESTABLECIDO, del PID 7388.
  - `10.10.20.53:50388 → 198.51.100.23:443`, SYN_ENVIADO, del mismo PID: intenta conectarse de nuevo y no puede porque el puerto del conmutador está deshabilitado.
  - `tasklist` muestra que el PID 7388 es `RuntimeBroker.exe`, en la sesión 3, la de Lucía. Un proceso de Windows que no tiene por qué hablar con una IP externa.
  - En el capítulo 21 se confirma que es el proceso inyectado por el implante.
  - Los SYN_ENVIADO hacia 10.10.20.10 (DC01), puertos 445 y 389, son normales en un equipo aislado y no son sospechosos.
- **Otros datos:** el escritorio remoto (3389) está a la escucha. Encaja con la sesión RDP de `adm-jsoler`.

**3. WinPmem.**
- **Herramienta y versión:** WinPmem 4.0 rc2 (`winpmem_mini_x64.exe`), ejecutado desde el pendrive (`E:\IR-TOOLS`).
- **Inicio y fin:** 11:20:04 y 11:27:36 según el reloj del equipo. Con la desviación son 11:20:02 y 11:27:34 UTC.
- **Hash:** el `sha256sum` se calculó de 12:27:51 a 12:31:02 locales, es decir, de 11:27 a 11:31 UTC. Coincide con la entrada del registro de actuaciones (fin a las 11:31).
- **Tamaño:** 19.042.140.160 bytes (unos 17,7 GiB), mayor que los 16 GiB de RAM. El formato RAW rellena con ceros los huecos del espacio físico (por ejemplo, entre 0x8B0A1000 y 0x100000000, reservados a dispositivos), así que el fichero mide lo que la dirección física más alta (`max_physical_memory_ 0x46f000000`).
- **SHA-256:** `e3643faf…b437`. Coincide con `PC-CONTA03_memoria.raw` en `L01_hashes_recepcion.txt` y en `L01_hashes_adquisicion.txt`.
- **Huella documentada:** el controlador se extrajo y se borró en `C:\Users\lferrer\AppData\Local\Temp\pme1A2B.tmp`. Esto deja rastro en la `$MFT` y el `$UsnJrnl` (capítulos 4 y 5).

**4. KAPE en DC01.**
- **Target:** `KapeTriage`, un target compuesto. Se expandió a 23 targets: `$MFT`, `$LogFile`, `$J`, `$Boot`, `$Secure_$SDS`, colmenas del sistema y de usuario, EventLogs, EventTraceLogs, Prefetch, Amcache, SRUM, ScheduledTasks, SUM, PowerShellConsole, LNK y JumpLists, papelera, WBEM, RDPCache, navegadores, cortafuegos y antivirus.
- **Prefetch: 0 ficheros.** DC01 es Windows Server 2022, que trae Prefetch desactivado por defecto (se confirma en el laboratorio 10). En los servidores, la ejecución se busca en otros artefactos: Amcache, eventos y SUM.
- **Ejemplos de artefactos del libro recogidos:** `$MFT` (cap. 4), `$J` (cap. 5), colmenas (cap. 7), Amcache (cap. 11), SRUM (cap. 12), EVTX (cap. 13), tareas programadas (cap. 18) y la base SUM (User Access Logging), muy útil en servidores.
- **Línea de la `$MFT`:** `2026-11-04 15:32:58.9134 | Info |   Copied deferred file 'C:\$MFT' to 'F:\TINTAROJA\DC01\tout\C\$MFT'. Hashing source file...`. Antes se aplazó, a las 15:30:19, por `UnauthorizedAccessException`. Es el comportamiento normal: KAPE copia en una segunda pasada, leyendo el volumen en bruto, los ficheros bloqueados.
- **Trampa horaria:** el registro está en hora local CET. Las 15:30:11-15:52:06 son 14:30-14:52 UTC, igual que en el registro de actuaciones.
- **Otros detalles a anotar:**
  - Hubo un aviso (`Warn`) con `Current.mdb` de SUM, que se resolvió con acceso en bruto.
  - Se copiaron 621 ficheros de 646 (25 duplicados).
  - El VHDX se generó con el nombre `2026-11-04T153011_DC01_triaje.vhdx`, y la copia maestra se llama `DC01_triaje.vhdx`. El renombrado debe constar en el cuaderno.
  - Se usó la cuenta `adm-cibanez`, cuya sesión genera su propio `NTUSER.DAT` y eventos 4624 en DC01, que son huellas del CSIRT.

**5. FTK Imager.**
- **Verificación:** sí se verificó. Verification started 13:31:49, finished 13:40:57.
- **Hashes:** MD5 `3b1fb54e…d0a2` y SHA-1 `a07c42c5…91fe`, los dos con el resultado *verified*, sin sectores defectuosos.
- **Coincidencia:** son los mismos hashes que `ewfinfo` y `ewfverify` del laboratorio 2.
- **Horas:** están en la hora local de la estación (CET). La adquisición fue de 12:05:13 a 12:31:48 UTC y la verificación terminó a las 12:40:57 UTC. Coinciden con el registro de actuaciones (12:05-12:41).
- **Detalle:** el modelo aparece a través del puente Tableau T7u, con el número de serie del SSD. Es lo esperable con un bloqueador.

**6. Huellas del equipo de respuesta en el Prefetch.** Todas las horas son del reloj del equipo (+2 s).

| Fichero | Origen |
| --- | --- |
| `TZUTIL.EXE` (11:15:09), `HOSTNAME.EXE` (11:15:12), `QUERY.EXE` y `QUSER.EXE` (11:15:24), `MANAGE-BDE.EXE` (11:15:40), `NETSTAT.EXE` (11:15:58), `TASKLIST.EXE` (11:16:12) | Script de estado previo |
| `WINPMEM_MINI_X64.EXE` (11:20:04) | Captura de memoria. Volúmenes E: (pendrive), F: (disco externo) y la carpeta Temp de lferrer |
| `SHA256SUM.EXE` (11:27:51) | Hash del volcado, desde `E:\IR-TOOLS\BIN` |
| `KAPE.EXE` (11:36:07) | Triaje, desde `E:\KAPE`, con salida en F: |

Notas:
- `query user` lanza `quser.exe`, por eso hay dos ficheros.
- **`BACKGROUNDTASKHOST.EXE` (11:42) no es nuestro ni del atacante.** Es una tarea en segundo plano de Windows, y su nombre lleva un hash nuevo porque en estos procesos anfitriones el hash incluye la línea de comandos (capítulo 10). Sirve para no atribuirse todo lo que aparece después de las 11:00.
- **Falta `WHOAMI.EXE`, aunque Clara lo ejecutó.** El `.pf` ya existía, porque lo creó el atacante en su reconocimiento del 02/11, así que no entra en el filtro de «creados». La ejecución del CSIRT lo modificó: subió el contador y sobrescribió la última ejecución. Es una alteración de un artefacto del atacante y hay que anotarla.
- `CMD.EXE` y `CONSENT.EXE` (la elevación de UAC) también existían antes y tampoco aparecen.
- **Otras huellas sin Prefetch:**
  - El controlador temporal de WinPmem.
  - La consola elevada.
  - El apagado por corte de alimentación a las 11:56.
  - Los inicios de sesión de `adm-cibanez` en DC01 y PC-COMER02.
  - Las sesiones de Tomás en el hipervisor.

**7. Por qué memoria primero.** A las 11:20 el implante estaba vivo en la memoria (proceso 7388 con código inyectado y conexión a 198.51.100.23). La memoria contenía además las credenciales en LSASS y las claves de sesión. Todo eso solo existe con el equipo encendido.

Con el orden inverso, habría que haber apagado el equipo para extraer el disco, y se habrían perdido:
- el proceso inyectado y su región `MZ`, que no está en el disco;
- la conexión al servidor de mando;
- la línea de comandos `--background`;
- los secretos en memoria.

El capítulo 21 depende por completo de esta captura. Además, el apagado ordenado habría ejecutado código del sistema y, quizá, del atacante. La imagen en frío no pierde nada por hacerse después: el disco no cambia con el equipo apagado.

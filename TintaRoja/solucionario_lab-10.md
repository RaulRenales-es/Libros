# Solucionario · Laboratorio 10 (no incluir en lab-10.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK. Hay 119 ficheros de Prefetch y 727 ejecuciones en la línea temporal.

**1. ¿Está activado?** Sí. `EnablePrefetcher` = **3** (programas y arranque), y el servicio SysMain es automático (`Start` = 2). Hay 119 `.pf` en uso.

**2. Ejecuciones de `rcl.exe`.** `RCL.EXE-6D1A2F3C.pf`, `RunCount` = **2**:
- `PreviousRun0` = **03/11/2026 02:05:41 UTC**;
- `LastRun` = **03/11/2026 03:02:17 UTC**.

Son las marcas internas de ejecución (FILETIME UTC). Con 2 ejecuciones (≤ 8) están todas. Lo corroboran las marcas del propio fichero:
- `SourceCreated` 02:05:51: se escribe unos 10 s después de la primera ejecución;
- `SourceModified` 03:02:27: unos 10 s después de la última.

La primera coincide con el inicio de la subida en el cortafuegos (02:05). La segunda es el relanzamiento tras el corte de las 03:00.

**3. Ruta y configuración.**
- **Ruta:** `\VOLUME{01dcb5a3e1f04c22-7a3b9e10}\USERS\PUBLIC\MUSIC\RCL.EXE`, es decir, `C:\Users\Public\Music\rcl.exe` (el número de serie 7A3B9E10 identifica el C: de PC-CONTA03).
- **Configuración:** `…\USERS\PUBLIC\MUSIC\RCLONE.CONF`.
- **Bibliotecas:** `WS2_32`, `MSWSOCK`, `DNSAPI`, `SCHANNEL`, `CRYPT32` y `WINHTTP` muestran red y TLS.
- **Matiz:** la lista corresponde a **la última ejecución** (03:02:17), porque Windows la reescribe en cada una.

**4. `rundll32.exe` del ataque.**
- **Fichero:** `RUNDLL32.EXE-9E1BC7A3.pf`, creado el 02/11 a las 10:15:43, con 1 ejecución a las **10:15:33**.
- **Por qué tiene otro hash:** hay otros seis `RUNDLL32.EXE-*.pf` (57CE4C41, 746C8563, 74B57606, 92FF7F1A, B8F795AC y BB578DEF) porque, en los procesos anfitriones (rundll32, svchost, dllhost, mmc, backgroundtaskhost), el hash incluye **la línea de comandos**. Cada invocación distinta genera su propio `.pf`.
- **Ficheros cargados:** `COMSVCS.DLL`, `DBGCORE.DLL` y `DBGHELP.DLL` (donde vive `MiniDumpWriteDump`) y **`\USERS\PUBLIC\L.DMP`**. Es el volcado de LSASS con `comsvcs.dll, MiniDump` (capítulo 14).

**5. Ejecutables del ataque (02-04/11, UTC).**

| Ejecutable (`.pf`) | Ejecuciones | Primera | Última | Ruta / nota |
| --- | --- | --- | --- | --- |
| POWERSHELL.EXE-DE2751F1 | 14 | 02/11 09:05:20 | 02/11 09:05:47 | Las dos del 02/11 son el LNK (dos dobles clics); las anteriores son de septiembre y octubre |
| MSEDGEUPDATE.EXE-7C2E91B4 | 3 | 02/11 09:05:58 | 04/11 07:52:41 | `C:\ProgramData\EdgeUpdate\`; 03/11 07:58:30 y 04/11 07:52:41 coinciden con los inicios de sesión de lferrer |
| WHOAMI.EXE-A5E8D3C2 | 3 | 02/11 09:20:12 | (04/11 11:15:15, dos veces, CSIRT: `whoami` y `whoami /groups`) | Reconocimiento |
| NET.EXE / NET1.EXE | 3 | 02/11 09:21:30 | 02/11 09:33:02 | Reconocimiento (09:27:44 intermedia) |
| NLTEST.EXE-E1C04A9B | 2 | 02/11 09:39:48 | 02/11 09:40:53 | Reconocimiento del dominio |
| RUNDLL32.EXE-9E1BC7A3 | 1 | 02/11 10:15:33 | 02/11 10:15:33 | Volcado de LSASS |
| RCL.EXE-6D1A2F3C | 2 | 03/11 02:05:41 | 03/11 03:02:17 | Exfiltración |
| TR.EXE-F07A6B25 | 1 | 04/11 02:33:14 | 04/11 02:33:14 | Ransomware, `C:\Windows\Temp` |
| CMD.EXE-B6944B64 | 19 | (2026-03) | 04/11 11:14:58 | Su ejecución de **04/11 02:33:40** es el `cmd /c wmic shadowcopy delete` de `tr.exe` (laboratorio 6) |

**6. Huellas de la adquisición.** Son los `.pf` creados el 04/11 a partir de las 11:15. Se distinguen porque:
- sus horas coinciden con el registro de actuaciones (laboratorios 1 y 3), con el desfase de +2 s del reloj;
- las tres herramientas propias del CSIRT referencian los volúmenes del pendrive `5C1E8A20` y del disco de destino `3E7A91C4`.

**Comandos de Windows del estado previo:** TZUTIL (11:15:09), HOSTNAME (11:15:12), WHOAMI (11:15:15, que modifica un `.pf` del atacante), QUERY y QUSER (11:15:24), MANAGE-BDE (11:15:40), NETSTAT (11:15:58), TASKLIST (11:16:12) y CMD (11:14:58).

**Las tres herramientas del CSIRT de las que habla Clara:**
- `WINPMEM_MINI_X64.EXE` (11:20:04, `\IR-TOOLS`);
- `SHA256SUM.EXE` (11:27:51, `\IR-TOOLS\BIN`);
- `KAPE.EXE` (11:36:07, `\KAPE`).

`BACKGROUNDTASKHOST.EXE-1F0B3C6D` (11:42:07) es una tarea de Windows y no hay que atribuírsela a nadie.

**7. FS01 y DC01.** `EnablePrefetcher` = **0** y SysMain deshabilitado (`Start` = 4), la configuración por defecto de Windows Server 2022. La carpeta existe pero está vacía. En ellos, la ejecución se demuestra con Amcache, eventos 4688/7045, BAM y SUM.

**8. `mstsc.exe`.** No hay ningún `MSTSC.EXE-*.pf` ni `PSEXEC*.pf`. Desde PC-CONTA03 no se lanzó el cliente de escritorio remoto, aunque FS01 registrara una conexión RDP **desde 10.10.20.53** (laboratorio 13).

La conexión salió con la IP del equipo pero no la inició un programa del equipo, sino el atacante desde fuera **a través de un túnel** (proxy SOCKS) del implante en `RuntimeBroker.exe` (capítulos 21 y 22). Es la pregunta abierta «¿túnel?».

Tampoco hay `.pf` de `WMIC.EXE`, porque `wmic` no existe en 24H2 (laboratorio 6).

**Para profundizar (respuesta esperada).**
- El mismo ejecutable copiado en dos carpetas genera dos `.pf` con distinto hash (el hash depende de la ruta).
- `rundll32.exe` con dos DLL o dos funciones distintas genera dos `.pf` diferentes (el hash incluye la línea de comandos).

**Nota de coherencia.** Los `.pf` de los procesos de arranque y de inicio de sesión cuentan la misma historia que el laboratorio 13:
- `LSASS.EXE` se ejecutó por última vez el **30/10 a las 07:41:24**, el último arranque del equipo. No hubo más reinicios.
- `USERINIT.EXE`, `DWM.EXE` y `FONTDRVHOST.EXE` coinciden con cada nuevo inicio de sesión: 30/10 07:44 (Lucía), 30/10 12:10 (RDP de adm-jsoler), 02/11 07:51, 03/11 07:58 y 04/11 07:52.
- `LOGONUI.EXE` marca los bloqueos y cierres de sesión; el último es el 04/11 a las 07:48:52, cuando Lucía cierra la sesión.

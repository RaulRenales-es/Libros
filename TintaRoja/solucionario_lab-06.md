# Solucionario · Laboratorio 6 (no incluir en lab-06.zip)

**1. Instantáneas de EV-01.** Hay **una** (Store 1): identificador `6f1c3e2a-8b41-4d7e-a2c5-1e9f0b7d3a64`, creada el **01/11/2026 a las 22:14:09.4182023 UTC** (23:14 en Valencia, domingo por la noche).
- **Quién la creó:** Restaurar sistema. Es el punto de restauración n.º 14, «Windows Modules Installer», de tipo APPLICATION_INSTALL, creado por `TrustedInstaller.exe` durante la instalación de la acumulativa KB5068861 (CBS.log de 21:41 a 22:31).
- **No fue una acción manual.** El punto anterior (n.º 13, 18/10) ya no tiene instantánea, porque su espacio se liberó.
- **Coherencia:** coincide con el fichero `{6f1c3e2a-...}{3808876b-...}` de `System Volume Information` en la `$MFT` del laboratorio 4.

**2. `Liquidaciones_Octubre_2026.xlsx`.**
- **En la instantánea** está con su nombre original, 1.384.112 bytes, modificado el 30/10/2026 a las 15:02:11. Su SHA-256 es `098fb2dc…19fdea8cd`, **igual que el de referencia** de la copia de seguridad del viernes.
- **En el listado actual** solo existe `Liquidaciones_Octubre_2026.xlsx.tinta`:
  - 1.384.624 bytes, es decir, 512 bytes más, que es el pie añadido por el cifrado;
  - modificado el 04/11 a las 02:38:28;
  - SHA-256 `76ba52f9…6bafb8`, **distinto**.
- **Creación conservada:** su fecha de creación (01/10 08:12:40) es la del original. El cifrado se hizo **sobre el mismo fichero**, que fue renombrado y sobrescrito, no copiado.

**3. Llegada de `tr.exe` y comienzo del cifrado** (diario del 04/11).
- **Llegada:** `C:\Windows\Temp\tr.exe` tiene `FileCreate` a las **02:33:12.6604** y se cierra a las 02:33:12.94.
- **Ejecución:** su Prefetch `TR.EXE-F07A6B25.pf` se crea a las 02:33:24. PECmd da una ejecución a las **02:33:14**.
- **Comienzo del cifrado:**
  - La primera nota `LEEME_TINTAROJA.txt` aparece en el Escritorio a las **02:33:44.16**.
  - El primer renombrado es `Desktop\Calendario_cierre_octubre.xlsx`, a las **02:33:44.30**.
  - El último renombrado es a las 02:39:17.99.
- **Volumen:** en total hay **212** ficheros renombrados (`RenameNewName` con `.tinta`) y **9** notas: Escritorio, Documents, las seis carpetas `Liquidaciones\2026-05` a `2026-10` y Downloads.
- **Despliegue:** antes del `FileCreate` aparece actividad de WinRM y PowerShell/Operational a las 02:30, que es el despliegue remoto desde DC01 (capítulo 19).

**4. Por qué no se borraron las instantáneas.**
- **El intento existió:** el Prefetch de `CMD.EXE` tiene una ejecución a las **02:33:40** (y su `.pf` se reescribe a las 02:33:50). Es la hora del intento de `wmic shadowcopy delete` de la biblia del caso.
- **No hay `WMIC.EXE-*.pf`:**
  - ni en el volcado de PECmd del 04/11;
  - ni ningún `FileCreate` ni `DataOverwrite` de un `.pf` de WMIC en el diario.
- **No existe `WMIC.exe`:** el listado de `C:\Windows\System32\wbem` (actual y de la instantánea) muestra `WmiPrvSE.exe`, `mofcomp.exe`, `scrcons.exe`, `unsecapp.exe`, `WinMgmt.exe` y `WmiApSrv.exe`, pero **no** `WMIC.exe`. En Windows 11 24H2 WMIC es una característica opcional que no viene instalada.
- **Conclusión:** `cmd.exe` se lanzó, pero el comando `wmic` no existía. La instantánea sobrevivió, y sigue en la imagen.
- **La lista de ficheros cargados de `TR.EXE` incluye `CMD.EXE`**, que es coherente con un `cmd /c wmic ...`.

**5. Carving.**
- **Resultado:** 412 ficheros recuperados y **ninguna** coincidencia con el hash de referencia.
  - Los 14 xlsx son temporales, versiones antiguas o un guardado intermedio del 23/10 sin las hojas por editorial.
  - Ningún fichero tiene la cabecera `TR!!` de los `.tinta`.
- **Por qué:** `tr.exe` **renombra y sobrescribe en los mismos clústeres** (`DataOverwrite` sobre el mismo `EntryNumber`), sin crear una copia cifrada ni borrar el original. El original no queda en el espacio no asignado.
- **Lo único útil del carving** son guardados intermedios antiguos de Excel. La instantánea es la vía buena.

**6. FS01 frente a PC-CONTA03.**
- **FS01:** `No Volume Shadow Snapshots found` en C: y en D:.
  - No había tarea de instantáneas.
  - Restaurar sistema no existe en Windows Server.
  - Su protección dependía de las copias de BKP01; la última buena era del 02/11 a las 23:00.
- **El intento de borrado en FS01:** en el servidor (Windows Server 2022) `wmic` sí existe, así que el comando de `tr.exe` habría funcionado si hubiera habido algo que borrar. Con los volcados no se puede saber si había instantáneas antes del ataque: el registro Application no tiene eventos de VSS del 01/11 al 04/11 y la configuración no muestra ninguna programada, así que lo más probable es que no las hubiera.
- **PC-CONTA03:** conservó su instantánea por dos razones combinadas. Restaurar sistema estaba activo y creó una con la actualización del domingo, y el ransomware dependía de una herramienta retirada.

**7. Novedades entre la instantánea y el volumen actual relacionadas con el ataque:**
- `C:\ProgramData\EdgeUpdate\` y `msedgeupdate.exe` (laboratorio 4);
- `C:\Users\Public\Music\` con `rcl.exe` y `rclone.conf` (`nc64.exe` no aparece porque se borró; `l.dmp` tampoco);
- `C:\Users\lferrer\AppData\Local\Temp\Temp1_FRA-2026-1187.zip\FRA-2026-1187.pdf.lnk`;
- `Recent\FRA-2026-1187.zip.lnk` y `Recent\LEEME_TINTAROJA.lnk`;
- los 212 `.tinta` y las 9 `LEEME_TINTAROJA.txt`;
- `NTUSER.DAT` de lferrer con otro hash. Es la «clave nueva en la colmena» del libro (la `Run` `EdgeUpdateCore`), que se ve en el laboratorio 18.

Es ruido y no está relacionado con el ataque: la caché de Edge, las definiciones y la plataforma de Defender del 02-04/11 y los registros de OneDrive y Teams.

**Para profundizar (respuesta esperada).** Con `--vss`, KAPE procesa también los ficheros de cada instantánea y añade el prefijo `VSS1_` a sus rutas de salida. La `NTUSER.DAT` de la instantánea no tiene el valor `EdgeUpdateCore` en `Software\Microsoft\Windows\CurrentVersion\Run`.

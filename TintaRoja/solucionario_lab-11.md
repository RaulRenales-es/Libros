# Solucionario · Laboratorio 11 (no incluir en lab-11.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK. La Shimcache de la colmena tiene 304 entradas y la de la memoria, 319.

**1. Shimcache.** La primera trampa del laboratorio está en la fuente.
- **Colmena SYSTEM (`L11_EV01_AppCompatCache.csv`): no aparece ninguno de los cuatro.** Windows solo vuelca la caché al valor `AppCompatCache` en un apagado o reinicio **ordenado**, y el último fue el 29/10 a las 16:04 (`ShutdownTime`, laboratorio 7). Desde el 30/10 el equipo no se reinició y el CSIRT lo apagó en caliente. La colmena muestra el estado del 29/10: `powershell.exe`, `whoami.exe` o `cmd.exe` aparecen muy abajo, con sus usos legítimos anteriores.
- Quien se quede solo con la colmena concluirá, **en falso**, que los ficheros del ataque no dejaron rastro en Shimcache. La ausencia en la colmena no prueba nada.
- **Memoria (`L11_EV02_ShimcacheMem.csv`, `windows.shimcachemem` sobre EV-02):** es la caché viva en el núcleo a las 11:20 del 04/11. Aquí sí están (`Order` 1 = la más reciente; fecha = última modificación del fichero según `$STANDARD_INFORMATION`, **no** de ejecución):

| Order | Ruta | Last Modified | Lectura |
| --- | --- | --- | --- |
| 11 | `C:\ProgramData\EdgeUpdate\msedgeupdate.exe` | **2023-06-14 10:22:31** | La fecha **manipulada** (timestomping): Shimcache guarda la SI, no la real |
| 13 | `C:\Windows\Temp\tr.exe` | 04/11 02:33:12.94 | Fecha de escritura del fichero, al llegar por WinRM |
| 18 | `C:\Users\Public\Music\rcl.exe` | 03/11 01:58:21 | Se dejó en disco a las 01:58 |
| 21 | `C:\Users\Public\Music\nc64.exe` | 02/11 10:22:04 | El fichero existió, aunque hoy está borrado |

- **Orden relativo:** de más reciente a más antiguo, msedgeupdate > tr > rcl > nc64. `msedgeupdate.exe` está por delante de `tr.exe` porque se volvió a consultar al arrancar el implante en el nuevo inicio de sesión de Lucía (04/11 07:52), justo después de `LogonUI.exe` (12).
- **Lo que hay encima (1-10):** las herramientas del CSIRT de la mañana del 04/11: `winpmem_mini_x64.exe` desde `E:\IR-TOOLS` (1), `tasklist`, `netstat`, `manage-bde`, `query`, `quser`, `whoami`, `hostname`, `tzutil` y `cmd` (2-10). Coinciden con el registro de actuaciones y el Prefetch (laboratorios 3 y 10). Hay que reconocerlas y descartarlas.
- **Qué demuestra:** que los cuatro ficheros **existieron** en esas rutas. No demuestra ejecución.
- **Para el informe:** citar la fuente (memoria EV-02) y explicar por qué la colmena no sirve en este equipo.

**2. Amcache de `rcl.exe`** (UnassociatedFileEntries):
- **SHA-1:** `6f2c9e1d84a7b3c05e9f1a2d7c4b8e3f0a6d15c9` (H-02; `FileId` con los cuatro ceros delante).
- **Tamaño:** 66.581.656 bytes.
- **Metadatos:** `ProductName` **Rclone**, `Publisher` `https://rclone.org`, `Version` **1.68.1**, `OriginalFileName` `rclone.exe`, descripción «Rsync for cloud storage».
- **LinkDate:** 1970-01-01, típico de los binarios de Go.
- **Qué es:** **rclone**, una herramienta legítima de sincronización con nubes, **renombrada**. Los metadatos de versión la delatan.
- **Ojo con el hash:** con más de ~31 MB, Amcache calcula el SHA-1 solo sobre la parte inicial. No coincidirá con un `sha1sum` del fichero completo. Hay que buscarlo por el hash de Amcache o recalcularlo igual.

**3. Amcache de `msedgeupdate.exe`.**
- **El implante:** SHA-1 H-01 (`b3e9a4c2…f5e2`), 412.672 bytes, **sin** ProductName, Publisher, Version ni OriginalFileName. **LinkDate 2026-10-27 14:02:19**: compilado una semana antes del ataque, aunque su SI diga 2023.
- **El legítimo** (`Program Files (x86)\Microsoft\EdgeUpdate\MicrosoftEdgeUpdate.exe`, AssociatedFileEntries): Microsoft Corporation, «Microsoft Edge Update» 1.3.187.41, LinkDate 2023-06-14 10:22:31, asociado a su programa instalado.
- **Conclusión:** el nombre imita al legítimo, pero no tiene editor ni versión y su fecha de compilación contradice las marcas que copió. Su clave se escribió el 02/11 a las 09:06:14.

**4. ¿Se ejecutó `nc64.exe`?** No hay evidencia de ejecución:
- **Prefetch:** no existe `NC64.EXE-*.pf` (laboratorio 10).
- **BAM:** no aparece para ningún SID.
- **Shimcache y Amcache** (SHA-1 `c5d061f8…f812`, el netcat conocido; clave escrita a las 10:22:31) solo prueban presencia. Amcache puede inventariar un ejecutable que nunca se ejecutó.
- **`$MFT` y diario:** creado a las 10:22:04 y borrado poco después (laboratorio 4).

Frase para el informe: «El fichero `nc64.exe` (netcat, SHA-1 `c5d061f8…f812`) estuvo presente en `C:\Users\Public\Music\` el 02/11/2026 desde las 10:22:04 UTC hasta su borrado; ninguno de los artefactos de ejecución analizados (Prefetch, BAM) registra su ejecución».

**5. BAM.**
- **Con el SID `…-1104` = MERIDIANO\lferrer:**
  - `msedgeupdate.exe` 04/11 07:52:41
  - **`rcl.exe` 03/11 03:40:09**
  - `rundll32.exe` 02/11 10:15:36
  - `powershell.exe` 02/11 09:06:03
  - `nltest.exe` 09:40:54
  - `net.exe` y `net1.exe` 09:33:03
  - `whoami.exe` 04/11 11:15:15 y `cmd.exe` 11:16:12 son **del CSIRT**, que trabajó en la sesión de Lucía (laboratorio 3) y sobrescribió el valor del atacante, como ocurrió con el Prefetch de `whoami`.
- **Con el SID `…-1108` = MERIDIANO\adm-jsoler**, el 30/10: `control.exe` 12:11, el instalador `KX_Driver_8.4.1101\Setup.exe` 12:13:55, `printui.exe` 12:15 y `explorer.exe` 12:41. Es la sesión de la impresora.
- **Cómo se identifican los SID:** con `L11_EV01_SAM_perfiles.txt` (ProfileList y SAM).

**6. `rcl.exe`: BAM frente a Prefetch.** Prefetch da los **inicios** (02:05:41 y 03:02:17), y BAM, **03:40:09**, que coincide con el **final** de la transferencia en el cortafuegos. BAM conserva una sola marca por programa y, en este caso, corresponde al momento en que el proceso terminó, como advierte el capítulo. Para el informe: la segunda ejecución empezó a las 03:02:17 y terminó hacia las 03:40:09.

**7. Por qué `tr.exe` no está en BAM.** BAM solo registra procesos lanzados **en el contexto de la sesión interactiva de un usuario**, bajo su SID.
- `tr.exe` se ejecutó el 04/11 a las 02:33:14. La sesión de Lucía seguía abierta y bloqueada (el implante latía en SRUM, laboratorio 12), pero `tr.exe` **no se lanzó desde ella**.
- Lo lanzó un proceso remoto, WinRM (`wsmprovhost.exe`), con la cuenta adm-jsoler y en una sesión de red no interactiva (laboratorio 19). Por eso no hay valor ni en la clave de lferrer ni en la de adm-jsoler.
- SRUM lo confirma: `tr.exe` figura con el SID de **adm-jsoler** (laboratorio 12).

**8. Tabla de existencia y ejecución.**

| Fichero | Shimcache | Amcache | Prefetch | BAM (lferrer) | Conclusión |
| --- | --- | --- | --- | --- | --- |
| `C:\ProgramData\EdgeUpdate\msedgeupdate.exe` | Sí, en memoria (11, fecha falsa 2023) | Sí, H-01, sin editor, compilado el 27/10 | Sí, 3 | 04/11 07:52:41 | Presente y ejecutado por lferrer |
| `C:\Users\Public\Music\rcl.exe` | Sí, en memoria (18) | Sí, H-02, Rclone 1.68.1 | Sí, 2 | 03/11 03:40:09 | Presente y ejecutado por lferrer |
| `C:\Users\Public\Music\nc64.exe` | Sí, en memoria (21) | Sí, netcat | No | No | Presente, sin evidencia de ejecución |
| `C:\Windows\Temp\tr.exe` | Sí, en memoria (13) | Sí, H-03 | Sí, 1 | No | Presente y ejecutado fuera de sesión de usuario |

**Para profundizar (respuesta esperada).**
- Tras copiar el ejecutable y abrir la carpeta en el Explorador, suele aparecer en **Shimcache** (en la colmena, solo después de reiniciar; antes, solo en memoria), porque el Explorador lo examinó, y a veces en **Amcache** en la siguiente pasada del inventario.
- Después de ejecutarlo aparecen **Prefetch** y **BAM**.
- La diferencia documenta por qué Shimcache y Amcache no bastan para afirmar ejecución.

# Solucionario · Laboratorio 12 (no incluir en lab-12.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK.

**1. Estado de SRUM.**
- **Estaba sucia.** `esentutl /mh` dice **`State: Dirty Shutdown`**, con los registros 0x113D-0x1140 requeridos. La última consistencia (`Last Consistent`) es del **29/10 a las 16:04:10**, el último apagado ordenado, y la base se abrió (`Last Attach`) en el arranque del 30/10 a las 07:41. Desde entonces el equipo no se reinició y el CSIRT lo apagó en caliente (04/11 11:56), así que la base nunca se cerró limpiamente.
- **Cómo se reparó:** con una **recuperación suave**, `esentutl /r sru /i`, que aplica los `SRU*.log` que están junto a la base de datos. Quedó en `Clean Shutdown`. No hizo falta la reparación agresiva (`/p`), que puede descartar datos.
- **Por qué sobre una copia:** la recuperación **modifica** el fichero. El cuaderno anota el hash de `SRUDB.dat` antes de recuperar e indica que es igual al original.

**2. Aplicación que más envió (02-04/11).** **`rcl.exe`**, con unos **4.704 MB**. Le siguen ms-teams (≈445 MB), OneDrive (≈174 MB), System (≈72 MB), **msedgeupdate.exe (≈37 MB)**, Outlook (≈32 MB) y msedge (≈31 MB).
- **Línea base (26-30/10):** Teams ≈706 MB, OneDrive ≈320 MB, System ≈124 MB, Outlook ≈72 MB y msedge ≈42 MB, **sin rcl.exe ni msedgeupdate.exe**.
- **Lo anómalo:** las aplicaciones normales mantienen sus patrones (algo menos el 02-04, porque hubo menos días de trabajo).

**3. `rcl.exe`.**

| Timestamp (fin del intervalo) | Intervalo | Enviados | Recibidos |
| --- | --- | --- | --- |
| 03/11 03:00:54 | 02:00-03:00 | 2.612.448.113 B (**2,61 GB**) | 31.224.901 B (31 MB) |
| 03/11 04:02:07 | 03:00-04:00 | 2.091.330.872 B (**2,09 GB**) | 25.118.420 B (25 MB) |

- **Total:** **4.703.778.985 bytes ≈ 4,7 GB** (4,38 GiB), con el SID `…-1104` = **MERIDIANO\lferrer**.
- **Encaje con los demás artefactos:** concuerda con el Prefetch (02:05:41 y 03:02:17) y con el final que marca BAM (03:40:09). El reparto entre los dos intervalos encaja con el corte de las 03:00 y el relanzamiento.
- **Detalle de lectura:** `Timestamp` es el **final** del intervalo, no el inicio.

**4. Tráfico de `msedgeupdate.exe`.**
- **Presencia:** aparece en **todos los intervalos** desde el 02/11 09:00-10:00 hasta el 04/11 07:00-08:00. Lucía cierra la sesión a las 07:48 y el implante muere con ella.
- **Inactividad:** entre 230 y 330 KB enviados y entre 150 y 240 KB recibidos por hora, muy regulares.
- **Picos:** coinciden con los momentos en que el atacante trabaja:
  - 02/11 09-10 h: 2,6 MB, reconocimiento;
  - 02/11 10-11 h: 5,9 MB, volcado de LSASS;
  - **03/11 01-02 h: 14,2 MB enviados y 9,1 MB recibidos**, la sesión RDP a FS01 a través del túnel SOCKS;
  - 03/11 02-03 h: 3,1 MB.
- **Después del nuevo inicio de sesión de las 07:52 del 04/11** el tráfico pasa a **`runtimebroker.exe`**, con el mismo patrón. Es el proceso en el que se inyecta el implante (capítulo 21: PID 7388).
- **Total enviado:** ≈**38 MB** (≈37,2 MB por msedgeupdate más ≈0,8 MB por RuntimeBroker).
- **Interpretación:** es el **latido de un canal de mando y control** (beaconing), más un uso como túnel.

**5. Interfaz.** La tabla de conectividad muestra una sola conexión continua desde el 30/10 a las 07:41:30 (no hubo reinicios). Todas las filas usan `InterfaceLuid` 1689399632855040, **`IF_TYPE_ETHERNET_CSMACD`** (cable), con el perfil `L2ProfileId` 268435458 = **meridiano.local** (DomainAuthenticated, `NetworkList`). Es la red corporativa. No hubo Wi-Fi ni otra red; la salida a Internet se produjo a través del cortafuegos de Meridiano.

**6. Otra aplicación anómala.**
- **No hay más envíos anómalos.**
- **Sí hay una recepción anómala:** **System** recibió unos **2,64 GB y 2,12 GB** en los mismos dos intervalos que rcl.exe. Es el redirector **SMB** del núcleo leyendo de `\\FS01\Compartido` los ficheros que rcl.exe enviaba a continuación. No es otro canal de salida: **corrobora el origen** de los datos (el servidor de ficheros).
- `svchost.exe [wuauserv]` recibe 1,8 GB el 01/11: es la actualización KB5068861 (laboratorio 6), una recepción legítima.

**7. Lo que SRUM no dice.**
- **Destino** (IP, puerto, dominio): el cortafuegos o el proxy (203.0.113.77), el DNS y la memoria (laboratorio 21).
- **Qué ficheros y carpetas:** `rclone.conf` y los registros de rclone, los registros de acceso a FS01 (eventos 5140/5145 si hay auditoría) y el diario de cambios y las marcas de acceso de FS01.
- **Hora exacta:** solo da intervalos de una hora. Hay que usar Prefetch, BAM y el cortafuegos.
- **Contenido o protocolo:** las capturas de red, si las hubiera, y la configuración de rclone (WebDAV).
- **La última hora antes del apagado brusco** (11:00-11:56 del 04/11) se perdió. No afecta al análisis.

**Para profundizar.** En `AppResourceUseInfo`, `tr.exe` (SID `…-1108`, **adm-jsoler**, en el intervalo 02:00-03:00 del 04/11) tiene `BackgroundBytesRead` = 25.024.601 y `BackgroundBytesWritten` = 24.554.585.
- **Coherencia:** los 212 ficheros cifrados de PC-CONTA03 suman 24.436.825 bytes antes del cifrado y 24.545.369 después, con 512 bytes de pie por fichero (`$MFT`, laboratorio 4). La lectura incluye además el propio ejecutable (587.776 bytes), y la escritura, las 9 notas de rescate.
- **Conclusión:** lee y escribe casi exactamente lo mismo, como corresponde a un cifrado **en el sitio** (laboratorio 6).
- **Otro dato:** `rundll32.exe` escribió 54.113.433 bytes el 02/11 entre las 10:00 y las 11:00, que es exactamente el tamaño de `l.dmp`.

# Solucionario · Laboratorio 20 (no incluir en lab-20.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK. `L20_EV03_carving.xml` mide 6,7 MB; búscalo por `<eid>` o por nombre de cuenta.

## 1. Registros vaciados

| Registro | Prueba | Hora (UTC) | Cuenta | Detalle |
| --- | --- | --- | --- | --- |
| **Security** | **1102** *The audit log was cleared*, EventRecordID **1** | 04/11 **02:59:12.33** | `MERIDIANO\adm-jsoler` | `SubjectLogonId = 0x7C1A2E9` |
| **System** | **104** *The System log file was cleared*, EventRecordID **1** | 04/11 **02:59:12.66** | `MERIDIANO\adm-jsoler` | `Channel = System` |

- Los dos son el **primer evento** de su registro: todo lo anterior a las 02:59:12 ha desaparecido de ambos.
- El EventRecordID vuelve a empezar en 1, que es lo que hace Windows al vaciar un registro.
- No hay más 104 en System, así que **no se vació ningún otro canal**. Si el atacante hubiera usado `for /F … wevtutil el`, habría un 104 por canal.
- **El LogonId `0x7C1A2E9`** reaparece en el EventRecordID 2 del Security, un **4634 de tipo 3** a las 02:59:14.01: la sesión de red que ordenó el vaciado se cierra dos segundos después. No es una sesión interactiva: es la sesión de PowerShell remoto (pregunta 3).
- **Lo que queda después:**
  - los dos reinicios de Iván Gil desde Hyper-V: 1074 de `vmicsvc.exe` a las 04:31:51 y 04:51:13, con sus 1100, 6006, 13, 12, 6005, 4608 y 6013;
  - el ruido de servicios hasta la suspensión de la VM (13:05).

## 2. Canales que no se vaciaron (`L20_EV03_canales_supervivientes.csv`)

| Canal | Qué aporta |
| --- | --- |
| TerminalServices-RemoteConnectionManager | 1149 a las 01:12:31 del 03/11: `MERIDIANO\adm-jsoler` autenticado desde **10.10.20.53** |
| TerminalServices-LocalSessionManager | 21 y 22 (01:12:33-34), sesión 2 desde 10.10.20.53; 24 (02:01:37) y 23 (02:01:38). Duración de la sesión del atacante: **49 minutos** |
| RemoteDesktopServices-RdpCoreTS | 131 (01:12:30, `10.10.20.53:60765`), 98 y 102 (02:01:37): la conexión TCP |
| TaskScheduler/Operational | 106 (01:38:45, registro de `\Microsoft\Windows\Maintenance\SysHealthCheck` por adm-jsoler), 110 y 129 (01:39:02, `health.exe`, PID 5216) y los 118/129 de los arranques (04:34:30 y 04:53:52) |
| WinRM/Operational | Sesión remota del 04/11: 169 y **91** a las **02:30:05**, las 43 operaciones de la espera y el cierre (02:59:13.78). Además, el uso legítimo de Javier (Administrador del servidor) el 03/11 a las 08:12 |
| Windows PowerShell | 400 (02:30:06.51) y 403 (02:59:13.95) del host `wsmprovhost.exe -Embedding` |
| PowerShell/Operational | Copia de `tr.exe` (4103 `PSCopyToSessionHelper`, 02:31:07.04), `Start-Process` (4104, 02:31:08.05), las 43 llamadas a `Get-Process tr` y, sobre todo, el **4104 `wevtutil cl Security; wevtutil cl System` a las 02:59:12.05** |

En resumen: el atacante borró los dos registros que más le preocupaban, pero los canales operativos cuentan su sesión RDP, su persistencia, el despliegue del ransomware y el propio borrado.

## 3. La orden en DC01 y cómo llegó a FS01

- **En DC01** (`L20_EV04_PowerShell.csv`): el 4104 de **02:30:03.88**, con `UserId S-1-5-18` (SYSTEM), contiene el script completo del laboratorio 19. Sus últimas líneas son:
  ```powershell
  while (Invoke-Command -Session $fs -ScriptBlock { Get-Process tr -ErrorAction SilentlyContinue }) { Start-Sleep -Seconds 30 }
  Invoke-Command -Session $fs -ScriptBlock { wevtutil cl Security; wevtutil cl System }
  $sesiones | Remove-PSSession
  ```
  Los otros seis 4104 del fichero son la copia nocturna legítima de las GPO (`C:\Scripts\Backup-GPO.ps1`, a las 05:00). Sirven de contraste.
- **El camino:**
  - PowerShell remoto (WinRM, puerto 5985) en la sesión `$fs` abierta a las 02:30:05 con las credenciales de adm-jsoler (token de tipo 9 de `wds.exe` en DC01);
  - `Invoke-Command` envía el bloque y FS01 lo ejecuta dentro de `wsmprovhost.exe`;
  - el 4104 de FS01 de las 02:59:12.05 contiene el mismo bloque.
- **La secuencia, al segundo:**
  - `tr.exe` se autoborra en FS01 a las 02:58:44.61 (diario);
  - la consulta de las 02:58:40.8 aún lo veía vivo, pero la de las 02:59:11.44 ya no;
  - el script pasa a la orden de borrado: 4104 a las 02:59:12.05, 1102 a las 02:59:12.33 y 104 a las 02:59:12.66;
  - a las 02:59:13-14 se cierran las sesiones.
- **Por qué el 1102 dice adm-jsoler y no SYSTEM:** en FS01, la sesión remota es un inicio de sesión de red de adm-jsoler (LogonId `0x7C1A2E9`). El atacante no tuvo que tocar FS01 a mano para borrarlo.

## 4. Continuidad de los EventRecordID

| Canal | EventRecordID (03-04/11) | Eventos | ¿Continuo? |
| --- | --- | --- | --- |
| RemoteConnectionManager | 2212 | 1 | Sí (el anterior, 2211, es el 1149 de Javier del 02/11) |
| LocalSessionManager | 6608-6611 | 4 | Sí |
| RdpCoreTS | 11923-11925 | 3 | Sí |
| TaskScheduler/Operational | 48444-48579 | 136 | Sí |
| WinRM/Operational | 21827-21934 | 108 | Sí |
| PowerShell/Operational | 2741-2793 | 53 | Sí |
| Windows PowerShell | 388-389 | 2 | Sí |
| Security (tras el vaciado) | 1-56 | 56 | Sí, desde el 1102 |
| System (tras el vaciado) | 1-24 | 24 | Sí, desde el 104 |

- **No hay huecos.** Las marcas de tiempo avanzan siempre y no hay ningún 1100 fuera de los dos reinicios documentados.
- **Conclusión:** el atacante **no eliminó eventos sueltos** ni manipuló los ficheros. Vació dos registros enteros, una técnica ruidosa que se delata sola.
- **Truco:** en Timeline Explorer, ordena por `Channel` y `EventRecordId` y añade una columna con la diferencia respecto a la fila anterior. Cualquier valor distinto de 1 dentro de un canal es un hueco que hay que explicar.

## 5. Los registros recuperados por carving

- **Cuántos:**
  - 4.089 registros completos (`<record>`) y 33 incompletos (`<lost_record>`), **4.122** en total;
  - proceden de **36 bloques** de 64 KB, de los 320 que tenía el Security vaciado (20.975.616 bytes), es decir, un 11 %;
  - cubren del 17/09 al **03/11 07:55**, con huecos.
- **Eventos del 03/11** (bloque de las 00:12:47-07:55:29, EventRecordID 2230541-2230661, completo):

| Hora (UTC) | Evento | Detalle |
| --- | --- | --- |
| 01:12:31.44 | 4624 tipo 3 | adm-jsoler desde 10.10.20.53, Kerberos: la autenticación de red previa (NLA) |
| **01:12:33.01** | **4624 tipo 10** ×2 + 4672 | adm-jsoler desde 10.10.20.53, LogonId **0x4B21D7E** (token elevado) y 0x4B21D9A (vinculado). **`WorkstationName = DESKTOP-TR7A91K`** |
| **01:38:45.33** | **4698** | Tarea creada: `\Microsoft\Windows\Maintenance\SysHealthCheck`, por adm-jsoler con `SubjectLogonId 0x4B21D7E`. `TaskContent` contiene el XML completo de la tarea, idéntico al del laboratorio 18 (`health.exe -q`, `BootTrigger`, `Hidden`) |
| 02:01:37.24 | 4779 | Sesión `RDP-Tcp#1` desconectada; `ClientName = DESKTOP-TR7A91K`, `ClientAddress = 10.10.20.53` |
| 02:01:38.90 / 02:01:40.02 | 4647 y 4634 ×2 | Cierre de la sesión |
| 02:05:41.66 | 4624 tipo 3 | **lferrer** desde 10.10.20.53: la conexión SMB de rclone para la exfiltración (se cierra a las 03:41:09) |

- **Lo que coincide con lo que ya sabías:** las horas del RDP coinciden al segundo con 1149, 21, 22, 24 y 23, y el 4698 coincide con el 106 de TaskScheduler.
- **Lo nuevo:**
  - **el nombre del equipo cliente**, `DESKTOP-TR7A91K`. Es la máquina virtual del atacante en la que se creó el LNK (capítulo 15). Esto confirma que la sesión RDP la abrió el atacante desde su máquina, a través del túnel de PC-CONTA03, y es la prueba de origen que faltaba en la flecha 2 del laboratorio 19;
  - la sesión SMB de lferrer durante la exfiltración;
  - el LogonId del atacante en FS01, que enlaza el 4698 con la sesión RDP.
- **Limitaciones según el informe:**
  - es una recuperación parcial: faltan unos 284 bloques, y la ausencia de un evento no prueba nada;
  - no hay nada posterior al 03/11 ~08:00, porque los clústeres se reutilizaron al crear el nuevo fichero y en los reinicios. **No están los inicios de sesión del 04/11**;
  - dos bloques (`head`) perdieron la cabecera y la tabla de plantillas: de ahí los `<lost_record>`, valores sin nombres de campo;
  - un bloque (`tail`) está cortado;
  - no se puede garantizar que todos los bloques sean del último fichero, aunque los EventRecordID encajan;
  - se cotejaron 40 registros al azar con DC01 y con Terminal Services, sin discrepancias.

## 6. El diario de cambios (02:55-03:05)

- **02:58:44.61:** `tr.exe` (entrada 94477) `FileDelete|Close`. Es el autoborrado, seguido de `~df71a2.tmp` (02:58:50, borrado a las 02:59:05), el fichero temporal del que se sirve.
- **02:59:12.4418-.4423:** `Security.evtx` (entrada **1290**), `DataTruncation` → `DataExtend|DataTruncation` → `DataOverwrite|DataExtend|DataTruncation|Close`.
- **02:59:12.7022-.7027:** lo mismo para `System.evtx` (entrada **1293**).
- **02:59:13.1172:** `Microsoft-Windows-PowerShell%4Operational.evtx` y `Microsoft-Windows-WinRM%4Operational.evtx`, solo `DataExtend|Close`. **Siguieron creciendo**, porque nadie los vació.
- **Qué significa:** los dos ficheros vaciados **conservan su entrada MFT** (mismo número y secuencia): no se borraron, se **truncaron**. El $LogFile del laboratorio 5 da el tamaño: de 20.975.616 a 69.632 bytes. Los clústeres liberados con el contenido antiguo quedaron en el espacio no asignado, y por eso el carving encontró bloques.
- **El orden de los hechos:** el ransomware termina y se borra (02:58:44), el script lo detecta en su siguiente consulta (02:59:11) y vacía los registros (02:59:12). Es la misma secuencia que dan los eventos, desde una fuente independiente.

## 7. Técnicas antiforenses del caso Tinta Roja

| Técnica (ATT&CK) | Dónde | Cómo se detecta | Lab. |
| --- | --- | --- | --- |
| Timestomping (T1070.006) | `msedgeupdate.exe` en PC-CONTA03, fechado el 14/06/2023 | $SI frente a $FN, fracciones a cero, entrada MFT incoherente, `BasicInfoChange` en el diario y el 4104 de `s.ps1`, que fija las fechas | 4, 5, 14 |
| Autoborrado (T1070.004) | `tr.exe` en FS01 | Diario (`FileDelete` 02:58:44), $LogFile, Prefetch y Amcache en los clientes | 5, 10, 19 |
| Borrado de herramientas (T1070.004) | `nc64.exe` en PC-CONTA03; `C:\Users\Public\l.dmp` (volcado de LSASS) | $MFT, Shimcache en memoria y Amcache | 4, 11 |
| Borrado de instantáneas (T1490) | `wmic shadowcopy delete` lanzado por tr.exe: en FS01 no había nada que borrar; en PC-CONTA03 `wmic` no existe (Windows 11 24H2); en PC-COMER02 se ejecutó | 4688, Prefetch WMIC y 7036 de VSS | 6, 19 |
| Enmascaramiento (T1036.005) | `msedgeupdate.exe` en `ProgramData\EdgeUpdate`, `rcl.exe` (rclone), `health.exe`, la tarea en `\Microsoft\Windows\Maintenance` y el servicio `WinDefendSync` («Windows Defender Sync Service») | Metadatos de versión vacíos, rutas anómalas, hashes y autor de la tarea | 11, 18 |
| Tarea oculta (T1053.005, con `Hidden`) | SysHealthCheck en FS01 | XML de la tarea, TaskCache y 106/4698 | 18, 20 |
| Ofuscación (T1027) | `powershell -w hidden -enc …` del LNK y `-EncodedCommand` de DC01 | 4688/400 con Base64 y 4104 con el texto en claro | 14, 19 |
| Ejecución en memoria e inyección (T1055) | Copia del implante en `RuntimeBroker.exe` (PID 7388) | Memoria (malfind) | 21, 22 |
| Túnel o proxy interno (T1090.001) | RDP a FS01 a través de PC-CONTA03 | Destino sin artefactos de cliente en el origen; `DESKTOP-TR7A91K` en el 4624 recuperado | 19, 20, 21 |
| Uso de herramientas legítimas (*living off the land*) | PsExec, WinRM, wevtutil, rclone, comsvcs.dll | 7045, 91, 4104, 4688 | 14, 19 |
| Borrado de registros (T1070.001) | Security y System de FS01 | 1102 y 104, canales operativos, 4104 en DC01, diario y carving | 20 |

## 8. Párrafo para el informe (respuesta al abogado)

> **Sobre el borrado del registro de seguridad de FS01.** El 4 de noviembre de 2026 a las 02:59:12 UTC se vaciaron los registros Security y System del servidor FS01. Lo **sabemos** por los eventos 1102 y 104 con que empiezan ambos registros. Los dos identifican a la cuenta MERIDIANO\adm-jsoler y a la sesión de red 0x7C1A2E9. El diario de cambios del volumen C: lo confirma de forma independiente: los dos ficheros se truncaron en ese mismo segundo. La orden quedó registrada íntegra en el controlador de dominio DC01 (evento 4104 de las 02:30:03) y en el propio FS01 (evento 4104 de las 02:59:12). Formaba parte del script que desplegó el ransomware por PowerShell remoto. Lo ejecutó el servicio malicioso WinDefendSync con las credenciales robadas de adm-jsoler.
>
> Lo que el atacante hizo en FS01 lo **sabemos** por fuentes que no borró:
> - los registros de Escritorio remoto: sesión del 3 de noviembre de 01:12 a 02:01 UTC desde 10.10.20.53;
> - el Programador de tareas: tarea SysHealthCheck creada a las 01:38;
> - WinRM y PowerShell: copia y ejecución de tr.exe a las 02:31 y borrado de los registros;
> - el controlador de dominio: autenticaciones y la ejecución de PsExec hacia DC01 a las 01:44;
> - el registro del usuario adm-jsoler en FS01;
> - el diario de cambios de los volúmenes C: y D:.
>
> Además, se han **recuperado** del espacio no asignado 4.122 eventos del registro borrado (36 de sus 320 bloques). Entre ellos están los inicios de sesión de Escritorio remoto de las 01:12:33, desde un equipo llamado DESKTOP-TR7A91K, y la creación de la tarea a las 01:38:45. Coinciden al segundo con las demás fuentes.
>
> **Deducimos** que el atacante no realizó en FS01 otras acciones relevantes no descubiertas, porque las fuentes independientes no muestran actividad del atacante en FS01 fuera de las dos ventanas descritas:
> - el diario de cambios;
> - los canales operativos;
> - el controlador de dominio;
> - los eventos recuperados.
>
> **No podemos saber** qué contenían los 284 bloques no recuperados del registro de seguridad, entre ellos los de la madrugada del 4 de noviembre. Por tanto, no podemos descartar con certeza absoluta acciones del atacante que solo hubieran quedado reflejadas en ese registro. FS01 no auditaba la creación de procesos ni el acceso a ficheros, así que ese registro tampoco habría contenido el detalle de los ficheros consultados.

## Para profundizar (orientación)

- **Inmediatamente después de vaciar** el registro, se suele recuperar una parte importante: los clústeres liberados siguen intactos.
- **Tras una hora de uso**, la proporción baja, sobre todo si el equipo reinicia, actualiza o crece el fichero de paginación.
- **Para medirlo**, compara el número de EventRecordID recuperados con el último registro anterior al vaciado.

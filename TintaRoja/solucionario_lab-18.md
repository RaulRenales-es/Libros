# Solucionario · Laboratorio 18 (no incluir en lab-18.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK. Hay 37 entradas de Autoruns, 9 filas de claves Run, 463 eventos de TaskScheduler de FS01, 27 servicios y 151 eventos del System de DC01.

**1. Autoruns de PC-CONTA03.**
- **El sospechoso:** **`HKCU\...\Run\EdgeUpdateCore`** → `C:\ProgramData\EdgeUpdate\msedgeupdate.exe`. Está en el perfil de lferrer.
  - `Signer` = **`(Not verified) Microsoft Corporation`**: los metadatos dicen «Microsoft Edge Update», versión 1.3.187.41, pero **no hay firma válida**.
  - **Ruta inusual:** un ejecutable en `ProgramData` lanzado desde la clave Run de un usuario.
  - **Hash:** SHA-256 `917a93c68e6a4c9d063e05a756ab80cd87403d1b3579af5ca9499ff3b606ee53` = **H-01** (laboratorio 10).
- **Comparación con el legítimo:** el Edge Update real tiene las tareas `MicrosoftEdgeUpdateTaskMachineCore/UA` y los servicios `edgeupdate`/`edgeupdatem`, firmados y en `Program Files (x86)\Microsoft\EdgeUpdate`. El nombre se parece, la ubicación y la firma no.
- **Otros sin firma, legítimos:**
  - `7-Zip` (`(Not verified) Igor Pavlov`): su extensión de shell no está firmada de origen.
  - La tarea **`\KYOCERA\KX Driver Check`**, que lanza `cmd.exe /c kxcheck.cmd` (un .cmd no se puede firmar). La instaló el controlador de la impresora el 30/10 a las 12:13 (laboratorio 7) y es la que ejecutó `cmd.exe` el 02/11 a las 14:10:33 (laboratorios 10 y 14). Es un buen ejemplo de entrada rara pero legítima.
- **El controlador `pmem`** (04/11 11:20:07) es de WinPmem, la adquisición de memoria del CSIRT (laboratorio 3). Se documenta como huella propia.

**2. La clave Run maliciosa.**
- **Clave:** `HKEY_USERS\<SID de lferrer>\Software\Microsoft\Windows\CurrentVersion\Run`, es decir `C:\Users\lferrer\NTUSER.DAT` → `Software\Microsoft\Windows\CurrentVersion\Run`.
- **Valor:** `EdgeUpdateCore`, tipo `REG_SZ`, datos `"C:\ProgramData\EdgeUpdate\msedgeupdate.exe"`.
- **LastWrite:** **2026-11-02 09:06:02.076 UTC**. La comparte con el valor `OneDrive`: LastWrite es de la **clave**, no de cada valor. Por eso se confirma con otra fuente.
- **Confirmación:**
  - el **4103 `Set-ItemProperty`** de las **09:06:02.07** (PID 6112), con `Name = EdgeUpdateCore` y el valor exacto;
  - el **4104** con el código de `s.ps1`, que termina con esa línea (laboratorio 14);
  - indirectamente, la escritura de `NTUSER.DAT` a las 09:06:07 en el diario (laboratorio 5).

**3. La tarea de FS01** (`L18_EV03_SysHealthCheck.xml`):

| Elemento | Valor |
| --- | --- |
| Ruta | `\Microsoft\Windows\Maintenance\SysHealthCheck`, entre las tareas de mantenimiento de Windows |
| Desencadenador | `BootTrigger`, al arrancar el equipo, con 1 minuto de retraso |
| Cuenta | `S-1-5-18` (**SYSTEM**), `RunLevel` = `HighestAvailable` |
| Acción | `C:\ProgramData\SysHealth\health.exe -q` |
| Autor | `MERIDIANO\adm-jsoler` |
| Fecha de registro | `2026-11-03T02:38:45.22`, en **hora local** de FS01 (CET), es decir **01:38:45 UTC** |
| Ocultación y resiliencia | `<Hidden>true</Hidden>` (no aparece en la consola salvo con «Mostrar tareas ocultas»), `AllowHardTerminate=false`, `ExecutionTimeLimit=PT0S` (sin límite) y reinicio cada 5 minutos hasta 999 veces si falla |

- **TaskCache:**
  - En `Tree\Microsoft\Windows\Maintenance\SysHealthCheck` están `Id` = `{7A1C3E92-…}`, `Index` = 3 y **`SD` presente**. El atacante **no** usó la técnica de borrar el descriptor: la tarea se ve con `schtasks /query` (aunque `Hidden` la esconde en la interfaz).
  - En `Tasks\{7A1C3E92-…}` están la ruta, el autor y la acción en binario.
  - `DynamicInfo` da la creación (03/11 01:38:45.33) y la **última ejecución, 04/11 04:53:52**.
  - La tarea también figura en `Boot\{…}`.
  - La LastWrite de las claves, 01:38:45.33, confirma la hora UTC.
- **Cuidado con la hora del XML:** el campo `Date` del XML se guarda en hora local sin zona horaria. Leído como UTC, daría una hora de error.

**4. Eventos que han sobrevivido.**
- **Lo que se perdió:** el Security de FS01 empieza con el 1102 de las 02:59:12, así que el **4698** (tarea creada) se borró.
- **Lo que queda**, en **Microsoft-Windows-TaskScheduler/Operational**, que el atacante **no vació**:

| Hora UTC | Evento | Detalle |
| --- | --- | --- |
| 03/11 01:38:45.33 | **106** | Tarea registrada; `UserContext` = **MERIDIANO\adm-jsoler** |
| 03/11 01:39:02.12 | **110** | Ejecutada **a mano** por adm-jsoler (prueba) |
| 01:39:02.12 | 100 / 129 / 200 | Iniciada; proceso `health.exe` **PID 5216**; acción iniciada |
| 04/11 04:34:30 | **118** / 100 / 129 / 200 | Arranque tras el primer reinicio del técnico (PID 2740) |
| 04/11 04:53:52 | **118** / 100 / 129 / 200 | Arranque tras el segundo reinicio (PID 2696) |

- **Lo que dice la ausencia:** no hay ningún 201 ni 102 de la tarea, porque `health.exe` no termina. Es un proceso residente.
- **Paradoja:** los dos reinicios del técnico de guardia **activaron** la puerta trasera.

**5. El servicio de DC01.**
- **En el registro** (`ControlSet001\Services\WinDefendSync`):

| Valor | Dato |
| --- | --- |
| DisplayName | **Windows Defender Sync Service** |
| Description | «Sincroniza la configuración de Microsoft Defender con las directivas del dominio.» |
| ImagePath | **`C:\Windows\Temp\wds.exe`** |
| Start | **2** (automático) |
| Type | 0x10 (proceso propio) |
| ObjectName | **LocalSystem** |
| LastWrite | 03/11 01:47:30.44 |

- **El 7045** del System, **03/11 01:47:30.44**: `WinDefendSync`, `auto start`, `user mode service`, `LocalSystem`.
  - Su `UserId` es **S-1-5-18**: lo instaló una sesión SYSTEM, la consola de PsExec con `-s`, igual que el 4697 con sujeto `DC01$` del laboratorio 13.
  - Tres minutos antes está el 7045 de **`PSEXESVC`** (01:44:12.58), con `UserId` = **SID de adm-jsoler** (-1108), arrancado a las 01:44:12 y detenido a las 01:58:40. PsExec borró su servicio al salir, por eso no está en la lista de servicios, pero el 7045 lo recuerda.
- **Por qué pasa desapercibido:**
  - el nombre imita a los de Microsoft Defender: `WinDefend`, `WdNisSvc`, `WdFilter`…;
  - en una lista alfabética queda **justo debajo de `WinDefend`**.

  Lo delatan la ruta (`Windows\Temp`; los binarios reales de Defender están en `ProgramData\Microsoft\Windows Defender\Platform\…`), la falta de firma y que no tiene ningún 7045 «hermano» en otros servidores.
- **Lo que no es malicioso:** los 7045 diarios de `MpKslDrv` (controlador temporal de las actualizaciones de firmas de Defender, en `Definition Updates\{GUID}`) son normales.

**6. WMI.** **No** hay suscripciones permanentes maliciosas en ninguno de los tres equipos.
- **Lo que hay:** en los tres aparece solo la vinculación `SCM Event Log Consumer` / `SCM Event Log Filter`, que viene de serie en Windows.
- **Eventos:** no hay eventos 5861 en ningún WMI-Activity/Operational.
- **Cómo se documenta:** «se buscó y no se encontró», con la herramienta y la fuente. No es lo mismo que «no se buscó».

**7. Persistencia que no es un programa.**
- **La cuenta `soporte.ti`**, miembro de **Domain Admins**, creada el 03/11 a las 01:31:10 (4720) y añadida al grupo a las 01:31:25 (4728) (laboratorio 13).
- **Credenciales robadas:**
  - las de **adm-jsoler** (volcado de LSASS, capítulo 22): mientras no se cambie su contraseña, son una llave;
  - las de cualquier otra cuenta con sesión en PC-CONTA03 o en FS01.
- **Riesgo de dominio:** después de dos días como administrador del dominio, el atacante pudo obtener el hash de `krbtgt`. De ahí el doble restablecimiento.

**8. Plan de erradicación** (antes de reconectar nada; cada paso, con acta y hash):

| Orden | Acción | Conservar antes como evidencia |
| --- | --- | --- |
| 1 | Aislar los tres equipos (ya hecho) y bloquear 198.51.100.23, 203.0.113.77 y los dominios del atacante en el perímetro | Registros del cortafuegos y del proxy |
| 2 | DC01: detener y deshabilitar `WinDefendSync`; borrar el servicio (`sc delete`) y `C:\Windows\Temp\wds.exe` | Copia de `wds.exe` con hash (H-05), exportación de la clave `Services\WinDefendSync`, System.evtx, memoria del proceso si sigue en ejecución |
| 3 | FS01: deshabilitar y borrar la tarea `SysHealthCheck`; borrar `C:\ProgramData\SysHealth\` | XML de la tarea, ramas `TaskCache\Tree`, `Tasks` y `Boot`, `health.exe` con hash (H-04), TaskScheduler/Operational.evtx |
| 4 | PC-CONTA03: borrar el valor `Run\EdgeUpdateCore` y `C:\ProgramData\EdgeUpdate\` | Ya están en EV-01 y EV-02 (imagen y memoria). No se toca el original |
| 5 | Dominio: deshabilitar `soporte.ti` y, tras documentarla, eliminarla | Atributos de la cuenta (`whenCreated`, `memberOf`, `pwdLastSet`), eventos 4720/4728 |
| 6 | Restablecer las contraseñas de adm-jsoler, de todas las cuentas privilegiadas y de servicio, y **dos veces la de krbtgt** (con el intervalo de replicación entre ambas) | Lista de cuentas y fechas de cambio |
| 7 | Reconstruir PC-CONTA03 desde cero (no limpiar) | La imagen EV-01 |
| 8 | Buscar en **todos** los equipos los mismos nombres, rutas y hashes (`EdgeUpdateCore`, `SysHealthCheck`, `WinDefendSync`, H-01/H-04/H-05) | Resultados de la búsqueda |
| 9 | Sesiones desconectadas: límite por directiva | GPO |
| 10 | Quitar a lferrer y a los usuarios de los administradores locales; desplegar LAPS | — |
| 11 | Cuentas de administración por niveles: Domain Admins solo en controladores de dominio | — |
| 12 | Alertas en tiempo real para 7045, 4697, 4698, 106, 4720 y 4728, y reenvío centralizado de registros | — |

**Para profundizar (respuesta esperada).**
- **Qué ocurre:** al borrar el valor `SD` de `TaskCache\Tree\...`, la tarea desaparece de `schtasks /query`, de `Get-ScheduledTask` y de la consola, pero sigue ejecutándose.
- **Qué la delata:**
  - el XML en `System32\Tasks`, si no se borró también;
  - las claves `Tree` (sin `SD`), `Tasks\{GUID}` y `Boot` o `Logon` de TaskCache;
  - los eventos 106, 129, 200 y 201 de TaskScheduler/Operational y el 4698 si hay auditoría;
  - el 4688 o Sysmon 1 del proceso hijo de `svchost.exe -k netsvcs -s Schedule`;
  - Autoruns, que lee TaskCache.
- **Lo que no la delata:** las herramientas que dependen de la API del Programador de tareas.

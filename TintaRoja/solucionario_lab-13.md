# Solucionario · Laboratorio 13 (no incluir en lab-13.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK. Hay 229 filas de PC-CONTA03, 168 de DC01, 10 de Terminal Services de FS01 y 56 del Security de FS01.

**1. Combinar.** Las cuatro tablas tienen las mismas columnas de EvtxECmd. En Timeline Explorer se abren juntas (o se concatenan) y se ordenan por `TimeCreated`. La columna `Computer` dice de qué equipo es cada fila. Todas las horas están en UTC.

**2. Por qué estaban las credenciales de adm-jsoler en PC-CONTA03 el 02/11.**
- **30/10 12:10:31:** un 4624 de **tipo 3** de adm-jsoler desde 10.10.20.31 (PC-SIST01), con su 4672. Es la autenticación de red previa (NLA) del escritorio remoto, que se cierra al segundo (4634 a las 12:10:34).
- **30/10 12:10:32:** 4779 de la sesión de consola de lferrer. Su sesión se desconecta de la consola para dejar paso a la remota (Windows 11 Pro solo admite una sesión activa).
- **30/10 12:10:33:** el 4624 de **tipo 10** (RemoteInteractive) de MERIDIANO\adm-jsoler desde PC-SIST01 (10.10.20.31), con `LogonId` **0x2B7F41C** y su 4672 (privilegios de administrador). Lleva un segundo 4624 enlazado (`TargetLinkedLogonId`), **0x2B7F4A6**, que es el token sin elevar.
- **30/10 12:41:02:** 4779, la sesión `RDP-Tcp#0` de adm-jsoler se **desconecta**. A las 12:44:10, 4778: Lucía vuelve a su consola.
- **Después:** **no hay ningún 4634 ni 4647** para 0x2B7F41C ni para 0x2B7F4A6 en todo el periodo, ni ningún 4778 de reconexión. La sesión siguió viva, desconectada, hasta la adquisición (el `query user` del laboratorio 3 la muestra como «Desc.» desde el 30/10 13:10 local).
- **Detalles que agravan:** `RestrictedAdminMode` y `RemoteCredentialGuard` = `%%1843` (No). Las credenciales se delegaron completas al equipo de destino y quedaron en LSASS.
- **Conclusión:** el volcado de LSASS del 02/11 a las 10:15:33 (laboratorio 10) se hizo con esa sesión abierta y se llevó el material de credenciales de adm-jsoler.

**3. Ataque de contraseñas.** En DC01, **12 eventos 4776** (validación NTLM) **fallidos**:
- **Cuenta atacada:** `administrador`.
- **Equipo de origen:** `Workstation` = **PC-CONTA03**.
- **Franja:** del **03/11 01:08:14 a 01:11:13 UTC**, uno cada 15-19 s.
- **Código:** **0xC000006A**, contraseña incorrecta.
- **Tipo:** **fuerza bruta (o diccionario) contra una sola cuenta**, no password spraying, que sería una contraseña contra muchas cuentas.
- **Resultado:** no tuvo éxito (ningún 4776 con `0x0` ni ningún uso posterior de `administrador`). Un minuto después el atacante usa adm-jsoler, que funciona **al primer intento**: tenía su contraseña.

**4. Entrada por escritorio remoto en FS01.** **03/11, desde 10.10.20.53** (PC-CONTA03):

| Hora UTC | Equipo | Canal | Evento | Qué prueba |
| --- | --- | --- | --- | --- |
| 01:12:29 | DC01 | Security | 4768 | TGT de adm-jsoler pedido desde `::ffff:10.10.20.53` (AES, `0x12`; preautenticación correcta) |
| 01:12:30 | DC01 | Security | 4769 | Ticket de servicio para `FS01$` desde 10.10.20.53 |
| 01:12:31 | FS01 | TerminalServices-RemoteConnectionManager/Operational | 1149 | Autenticación de red correcta de MERIDIANO\adm-jsoler desde 10.10.20.53 |
| 01:12:33 | FS01 | TerminalServices-LocalSessionManager/Operational | 21 | Inicio de sesión RDP, sesión 2, desde 10.10.20.53 |
| 01:12:34 | FS01 | LocalSessionManager | 22 | Arranque del shell (Explorador) |
| 01:12:33-35 | DC01 | Security | 4768 / 4769 | La sesión ya abierta en FS01 pide su propio TGT, ahora desde 10.10.20.20 |
| 02:01:37-38 | FS01 | LocalSessionManager | 24 y 23 | Desconexión y cierre de la sesión |

- **Sobre el 4769:** el evento registra la **cuenta del servicio**, `FS01$`, no el SPN `TERMSRV/FS01` que pidió el cliente. Que fuera escritorio remoto lo demuestran el 1149 y el 21 dos segundos después.
- **Contraste:** el 02/11 a las 08:40 hay otra sesión RDP de adm-jsoler en FS01 desde **10.10.20.31**, la de Javier, que termina a las 09:02. Ese es el origen habitual; el del 03/11 no.

**5. Cuenta creada.**
- **01:31:10:** **4720**, adm-jsoler crea **`soporte.ti`** (`SubjectLogonId` 0x5A31C2E). En el mismo segundo, 4722 (habilitada), 4724 (contraseña establecida) y 4738 (cambios).
- **01:31:25:** **4728**, `soporte.ti` añadida a **Domain Admins** (`SubjectLogonId` 0x5A3297F).
- **Entre ambos:** **15 segundos**.
- **Origen:** las dos sesiones son 4624 de tipo 3 desde **10.10.20.20** (FS01), de un segundo cada una. Es la firma de dos órdenes `net user ... /add /domain` y `net group "Domain Admins" ... /add /domain` lanzadas desde la consola que el atacante abrió en FS01 a las 01:29 (laboratorio 8).

**6. La sesión de las 01:44 en DC01** (`LogonId` **0x5B0E3D1**):

| Hora | Evento | Detalle |
| --- | --- | --- |
| 01:44:11 | 4769 | Ticket para `DC01$` desde 10.10.20.20 |
| 01:44:12 | 4624 | **Tipo 3** (red), adm-jsoler desde 10.10.20.20, Kerberos |
| 01:44:12 | 4672 | Privilegios especiales |
| 01:44:12 | 5140 | Acceso a `\\*\ADMIN$` |
| 01:44:12 | 5145 | Escritura (`0x2`) de **`PSEXESVC.exe`** en ADMIN$ |
| 01:44:12 | 5140 / 5145 | `IPC$` y la tubería `svcctl` (administrador de servicios remoto) |
| 01:44:12 | 4697 | Servicio **PSEXESVC** instalado, `%SystemRoot%\PSEXESVC.exe` |
| 01:44:13 | 5145 ×3 | Tuberías `PSEXESVC-FS01-4128-stdin/stdout/stderr` |
| 01:58:40 | 4634 | Fin de la sesión |

- **Qué sugiere:** un inicio de red que copia un binario a ADMIN$, habla con `svcctl` e instala un servicio con tuberías con nombre es **PsExec** desde FS01 contra DC01 (capítulo 19).
- **Lo que vendrá:** el 04/11 a las 02:30:02 hay en DC01 un 4624 de **tipo 9** (NewCredentials) de `SYSTEM` con `TargetOutboundUserName` = adm-jsoler, seguido de tres 4648 (credenciales explícitas) hacia FS01, PC-CONTA03 y PC-COMER02. Es el despliegue del ransomware por WinRM (laboratorio 19).
- **Qué hizo con él:** a las **01:47:30** aparece otro 4697, **`WinDefendSync`** (`C:\Windows\Temp\wds.exe`, inicio automático, LocalSystem). Su sujeto es `DC01$` / `0x3e7`: se creó desde la consola SYSTEM de PsExec (`-s`). Es la persistencia del capítulo 18.

**7. El Security de FS01.** Su primer evento (registro **1**) es un **1102** del **04/11 a las 02:59:12**, *The audit log was cleared*, con la cuenta **MERIDIANO\adm-jsoler**. Todo lo anterior se borró. Lo que sigue son los dos reinicios del técnico de guardia (1100 y 4608 a las 04:32 y 04:51), el acceso de igil desde PC-SIST04 a las 05:05 y los accesos de la plantilla por la mañana.

La respuesta a la pregunta 4 sale de:
- los **canales operativos de Terminal Services** de FS01, que `wevtutil cl Security` no toca;
- el **Security de DC01**, que registra las autenticaciones del dominio aunque el destino se haya borrado.

**8. Medidas (al menos tres):**
- **Modelo por niveles:** prohibir que las cuentas de administración del dominio inicien sesión en estaciones de trabajo (GPO *Denegar el inicio de sesión a través de Servicios de Escritorio remoto* y *localmente* para Domain Admins en los equipos de nivel 2). Administrar con cuentas de nivel 2 o con **LAPS**.
- **Límite a las sesiones desconectadas:** directiva *Establecer límite de tiempo para sesiones desconectadas* (por ejemplo, 1 hora).
- **RDP con Restricted Admin o Remote Credential Guard** para que las credenciales no viajen al destino. **Credential Guard** y **LSA como proceso protegido (RunAsPPL)** en los clientes (laboratorio 7: RunAsPPL ausente).
- **Protected Users** para las cuentas privilegiadas, **MFA** para el acceso administrativo, contraseñas largas y únicas con comprobación de diccionario.
- **Detección:** alertas en tiempo real para 4720, 4728 y 4697/7045 en DC, ráfagas de 4776/4771, 1102, y 1149 o 4624 de tipo 10 con cuentas privilegiadas desde estaciones que no son de administración.
- **Respuesta:** deshabilitar `soporte.ti`, restablecer las contraseñas privilegiadas y **dos veces la de krbtgt**.
- **Auditoría y registros:** aumentar el tamaño de Security y reenviarlo a un sistema central, para que un `wevtutil cl` no deje al servidor sin historia.

**Para profundizar (respuesta esperada).**
- **Cerrando la ventana:** el destino registra 4779 y LocalSessionManager 24. `qwinsta` muestra la sesión como `Disc`. No hay 4634.
- **Con `logoff`:** el destino registra 4647, 4634 (para los dos `LogonId` enlazados) y LocalSessionManager 23. La sesión desaparece de `qwinsta`.

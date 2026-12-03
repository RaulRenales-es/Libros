# Solucionario · Laboratorio 19 (no incluir en lab-19.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK. Abre los cuatro `L19_EVxx_EvtxECmd.csv` juntos en Timeline Explorer: tienen las mismas columnas y se distinguen por `Computer` y `Channel`. Recuerda que el Security y el System de FS01 empiezan a las 02:59:12 del 04/11, porque se vaciaron.

## 1. RDP: PC-CONTA03 → FS01 (03/11)

**Artefactos de destino.**

| Hora (UTC) | Dónde | Evento | Qué dice |
| --- | --- | --- | --- |
| 01:12:29.77 | DC01 Security | 4768 | TGT para adm-jsoler pedido **desde 10.10.20.53** (PC-CONTA03) |
| 01:12:30.12 | DC01 Security | 4769 | Ticket de servicio `FS01$` para adm-jsoler, desde 10.10.20.53 |
| 01:12:30.90 | FS01 RdpCoreTS | 131 | Conexión TCP aceptada desde `10.10.20.53:60765` |
| 01:12:31.31 | FS01 RdpCoreTS | 98 | Conexión establecida |
| 01:12:31.55 | FS01 RemoteConnectionManager | 1149 | Autenticación de red correcta: `MERIDIANO\adm-jsoler` desde 10.10.20.53 |
| 01:12:33.09 | FS01 LocalSessionManager | 21 | Inicio de sesión, sesión 2, dirección 10.10.20.53 |
| 01:12:34.44 | FS01 LocalSessionManager | 22 | Shell iniciado (escritorio) |
| 01:12:33.22-35.04 | DC01 Security | 4768/4769 | La sesión ya abierta en FS01 pide su propio TGT, ahora desde 10.10.20.20 |
| 02:01:37.14 / 37.22 / 38.99 | FS01 | 102, 24, 23 | Fin de la conexión, desconexión y cierre de la sesión 2 |

- **No hay 4624 de tipo 10 en FS01**, porque su Security se vació a las 02:59:12 del 04/11. Los canales de Terminal Services, en cambio, no se tocaron. Es un buen ejemplo de por qué conviene conocer varias fuentes para el mismo hecho.
- **Contexto:** entre 01:08:14 y 01:11:23 hay en DC01 doce 4776 fallidos (`0xc000006a`) contra `administrador` con la estación `PC-CONTA03`. El atacante probó primero la cuenta de administrador y luego entró con adm-jsoler, cuya contraseña había sacado del volcado de LSASS del 02/11 (laboratorio 14).
- **No confundir:** la conexión de Javier del 02/11 (08:40-09:02, desde 10.10.20.31, PC-SIST01) es legítima y deja exactamente los mismos eventos. Lo que distingue a la del atacante es el origen, la hora y lo que pasó después.
- **Nota sobre el 4769.** El evento registra el nombre de la cuenta del servicio, `FS01$`, no el SPN `TERMSRV/FS01` con el que se pidió el ticket. Por eso, en un DC real, verás `FS01$` y no `TERMSRV/FS01`.

**Artefactos de origen en PC-CONTA03: ninguno.**

| Artefacto de cliente | Resultado | Fuente |
| --- | --- | --- |
| Prefetch `MSTSC.EXE-*.pf` | No existe | `L19_EV01_PECmd.csv`, comprobación [4] |
| `Terminal Server Client\Servers` y `\Default` (MRU) | La clave no existe ni en lferrer ni en adm-jsoler | `L19_RECmd_MovimientoLateral.csv` |
| `Default.rdp` | No existe en ningún perfil | Comprobación [1] |
| Caché de mapas de bits (`bcache*.bmc`, `Cache*.bin`) | No existe | Comprobación [2] |
| Jump List de mstsc (AppID `1bc392b8e104a00e`) | No existe | Comprobación [3] |
| `TerminalServices-RDPClient/Operational` | 0 eventos; el registro nunca se ha escrito | Comprobación [6] |
| 4648 en PC-CONTA03 a las 01:12 | No hay | `L19_EV01_EvtxECmd.csv` |
| Otros clientes (mRemoteNG, PuTTY, chisel, ngrok…) | Nada | Comprobación [5] |

- **Trampa:** en el registro de PC-CONTA03 sí hay un 1149 y unos 21-25 del 30/10 a las 12:10. Son la conexión **entrante** de Javier desde PC-SIST01 para instalar la impresora (laboratorio 13). PC-CONTA03 fue ahí destino, no origen.
- **Cómo se explica.** La conexión salió de la IP de PC-CONTA03, pero no de su cliente de escritorio remoto. Lo coherente es un **túnel o proxy**: el implante (`msedgeupdate.exe`, que a esa hora seguía vivo en la sesión bloqueada de Lucía) reenvía hacia FS01 el tráfico que el atacante genera con su propio cliente, desde su máquina. Para FS01 y DC01 todo llega desde 10.10.20.53, incluida la autenticación Kerberos. Para PC-CONTA03 solo hay un proceso que mueve bytes. Se confirmará con la memoria (capítulo 21).
- **Otra explicación posible:** un cliente RDP distinto del de Windows, ejecutado desde memoria. Es menos probable, porque tampoco hay ningún ejecutable ni Prefetch nuevo a esa hora.

## 2. PsExec: FS01 → DC01 (03/11)

**En el origen (FS01).**
- **Amcache** (`L19_EV03_Amcache_UnassociatedFileEntries.csv`): `c:\windows\temp\psexec64.exe`, «Sysinternals PsExec» 2.43, SHA-1 `3e2f1a8b9c0d7e6f5a4b3c2d1e0f9a8b7c6d5e41`, entrada escrita a las 01:44:09.66. Es la misma ruta que el diario del laboratorio 5 (creado a las 01:43:51).
- **Registro** del NTUSER.DAT de adm-jsoler: `Software\Sysinternals\PsExec`, `EulaAccepted` = 1, LastWrite **01:44:10.0871203**.
- **No hay:** Prefetch (deshabilitado en Windows Server) ni el 4648 que dejaría PsExec al conectar (el Security de FS01 se vació).

**En el destino (DC01).**

| Hora (UTC) | Evento | Detalle |
| --- | --- | --- |
| 01:44:11.88 | 4769 | Ticket `DC01$` para adm-jsoler desde 10.10.20.20 |
| 01:44:12.015 | 4624 tipo 3 + 4672 | adm-jsoler desde 10.10.20.20, LogonId `0x5B0E3D1`, privilegios de administrador |
| 01:44:12.135 / .145 | 5140 / 5145 | `\\*\ADMIN$` y escritura de `PSEXESVC.exe` (AccessMask 0x2) |
| 01:44:12.425 / .435 | 5140 / 5145 | `\\*\IPC$` y `svcctl` (administrador de servicios remoto) |
| 01:44:12.575 | 4697 | Servicio instalado: `PSEXESVC`, `%SystemRoot%\PSEXESVC.exe`, por adm-jsoler |
| **01:44:12.576** | **7045** | El mismo servicio en System (inicio a petición, LocalSystem) |
| 01:44:12.88 | 7036 | PSEXESVC en ejecución |
| 01:44:13.22-.24 | 5145 | Canalizaciones `PSEXESVC-FS01-4128-stdin/stdout/stderr`: el PID 4128 es PsExec en FS01 |
| 01:47:30.44 | 4697 / 7045 | Desde esa consola (SYSTEM) se instala **WinDefendSync** (`wds.exe`), la persistencia del laboratorio 18 |
| 01:58:40.23 / .66 | 4634 / 7036 | Fin de la sesión y PSEXESVC detenido |

- **En el registro de DC01**, RECmd recupera del espacio libre de la colmena la clave **borrada** `Services\PSEXESVC` (columna `Deleted` = True, LastWrite 01:44:12.58). PsExec elimina el servicio al terminar, pero la clave sobrevive como celda libre.
- **Segundos entre la licencia y el servicio:** de 01:44:10.087 a 01:44:12.576 pasan **2,5 s**. Hasta el 4624 en DC01 pasan 1,9 s. Es decir, el atacante aceptó la licencia la primera vez que ejecutó PsExec y conectó al momento.

## 3. El script de despliegue en DC01 (04/11)

**Dónde está:** canal `Microsoft-Windows-PowerShell/Operational` de DC01, evento **4104** de las **02:30:03.88**. El 400 de las 02:30:03.21 muestra la línea de lanzamiento: `powershell.exe -NoP -NonI -W Hidden -EncodedCommand …`. El Base64 es el mismo script en UTF-16LE.

```powershell
$objetivos = 'FS01','PC-CONTA03','PC-COMER02'
$sesiones = @()
foreach ($e in $objetivos) {
    $s = New-PSSession -ComputerName $e
    $sesiones += $s
    Copy-Item C:\Windows\Temp\tr.exe -Destination C:\Windows\Temp\ -ToSession $s
    Invoke-Command -Session $s -ScriptBlock { Start-Process C:\Windows\Temp\tr.exe -ArgumentList '-p D: -n LEEME_TINTAROJA.txt' }
    Start-Sleep -Seconds (Get-Random -Minimum 90 -Maximum 150)
}
$fs = $sesiones | Where-Object { $_.ComputerName -eq 'FS01' }
while (Invoke-Command -Session $fs -ScriptBlock { Get-Process tr -ErrorAction SilentlyContinue }) { Start-Sleep -Seconds 30 }
Invoke-Command -Session $fs -ScriptBlock { wevtutil cl Security; wevtutil cl System }
$sesiones | Remove-PSSession
```

- **Objetivos:** FS01, PC-CONTA03 y PC-COMER02, en ese orden.
- **En cada uno:** abre una sesión de PowerShell remoto, copia `tr.exe` por esa sesión (`Copy-Item -ToSession`, sin SMB) y lo lanza con `-p D: -n LEEME_TINTAROJA.txt`. Luego espera entre 90 y 150 s. El 4103 de `Start-Sleep` da 120, 147 y 117 s.
- **Solo en FS01:** cada ~30 s pregunta si `tr` sigue vivo (43 consultas, de 02:37:45 a 02:59:11). Cuando desaparece, vacía Security y System con `wevtutil` y cierra las tres sesiones.
- **Quién lo ejecuta.** El 4104 lleva el SID `S-1-5-18`: el proceso es de **SYSTEM**. Lo lanzó el servicio WinDefendSync (`wds.exe`) tras crear a las 02:30:02.88 un inicio de sesión de **tipo 9** (NewCredentials) con `TargetOutboundUserName` = adm-jsoler. En local sigue siendo SYSTEM, pero hacia la red se presenta como adm-jsoler. Por eso los tres 4648 (02:30:05, 02:33:08 y 02:35:41) tienen como sujeto `DC01$` y como cuenta adm-jsoler.
- **Del lado del cliente** también lo cuenta WinRM/Operational de DC01: un **evento 6** por destino (`FS01/wsman?PSVersion=5.1.20348.2849`, etc.), pares 145/132 por cada operación y, al final, 16 y 33 por cada sesión (02:59:13-14).

## 4. Pruebas de la ejecución remota en cada destino

**FS01 (sesión desde las 02:30:05).**
- WinRM/Operational: 169 (`MERIDIANO\adm-jsoler`, Kerberos) y **91** a las **02:30:05.33**.
- Windows PowerShell 400 a las 02:30:06.51 con `HostApplication = C:\Windows\system32\wsmprovhost.exe -Embedding`, y PowerShell/Operational 53504, 40961 y 40962.
- 4103 `PSCopyToSessionHelper` con `copyToFilePath = C:\Windows\Temp\tr.exe` a las **02:31:07.04**, el mismo instante del `FileCreate` del diario (laboratorio 5).
- 4104 con el `Start-Process` a las 02:31:08.05 (el cifrado empieza a las 02:31:40).
- 4104 con `wevtutil cl Security; wevtutil cl System` a las **02:59:12.05**, seguido del 1102 (02:59:12.33, LogonId `0x7C1A2E9`) y del 104 (02:59:12.66).
- El 4634 de las 02:59:14.01 cierra **ese mismo LogonId `0x7C1A2E9`**, de tipo 3: es el único rastro en Security de la sesión de red que vació el registro.
- Amcache: `c:\windows\temp\tr.exe`, SHA-1 H-03, entrada de las 02:31:13.
- En DC01: 4648 a FS01 (02:30:05.01) y 4769 `FS01$` (02:30:05.10).

**PC-CONTA03 (sesión desde las 02:33:08).**
- Security: 4624 tipo 3 de adm-jsoler desde **10.10.20.10** (DC01), LogonId `0x6E21D04`, a las 02:33:08.66, y 4634 a las 02:59:13.66.
- WinRM 169 y **91** a las 02:33:08.68-.70.
- **4688**: `wsmprovhost.exe` (PID 6408) a las 02:33:09.45 → `tr.exe` (PID 7240) a las **02:33:14.00** → `cmd /c wmic shadowcopy delete /nointeractive` a las 02:33:40.
- PowerShell: 400 de wsmprovhost, 4103 `PSCopyToSessionHelper` (02:33:12.66), 4104 y 4103 del `Start-Process`, y 403 a las 02:59:13.60.
- Prefetch: `TR.EXE-F07A6B25.pf`, una ejecución a las 02:33:14. Amcache: tr.exe con SHA-1 H-03.

**PC-COMER02 (sesión desde las 02:35:42).**
- Security: 4624 tipo 3 de adm-jsoler desde 10.10.20.10, LogonId `0x1D4E7A2`, a las 02:35:42.66, y 4634 a las 02:59:14.33.
- WinRM 169 y **91** a las 02:35:42.86-.88.
- PowerShell: 400 de wsmprovhost a las 02:35:44.06, 4103 `PSCopyToSessionHelper` (02:35:46.91) y 4104 y 4103 del `Start-Process` (02:35:48.14).
- Prefetch:
  - `WSMPROVHOST.EXE-EF06207C.pf`: ejecución única a las 02:35:43. Entre sus ficheros cargados están el perfil nuevo de adm-jsoler (`STARTUPPROFILEDATA-NONINTERACTIVE`) y **`\WINDOWS\TEMP\TR.EXE`**, que es el fichero que escribió.
  - `TR.EXE-3C9D1E07.pf`: ejecución única a las **02:35:48**. Toca ficheros de `Documents\Comercial` de mvidal y deja `LEEME_TINTAROJA.TXT` en su escritorio.
  - `WMIC.EXE-A7D06383.pf`: 02:36:14, y `CMD.EXE`, con una ejecución a las 02:36:14 en `PreviousRun0`. La última es la del CSIRT (15:15:02).
- System: 7036 «Instantáneas de volumen» en ejecución a las 02:36:15. En Windows 10, a diferencia de PC-CONTA03 (Windows 11 24H2), `wmic` existe y el borrado de instantáneas sí se ejecutó.
- Amcache: tr.exe con SHA-1 H-03, entrada de las 02:35:53.
- **Sin 4688:** PC-COMER02 no audita la creación de procesos. La relación padre-hijo se apoya en el Prefetch y en PowerShell.

## 5. El proceso padre de tr.exe

- **Comprobado directamente en PC-CONTA03:** 4688 de `tr.exe` con `ParentProcessName = C:\Windows\System32\wsmprovhost.exe` y `ProcessId = 0x1908` (6408), que es el wsmprovhost creado a las 02:33:09.
- **En FS01 y PC-COMER02 se deduce:**
  - el `Start-Process` está registrado en el runspace cuyo `HostApplication` es `wsmprovhost.exe -Embedding` (`HostName = ServerRemoteHost`);
  - en PC-COMER02, además, el Prefetch de wsmprovhost incluye `TR.EXE` entre sus ficheros.
- **Qué indica:**
  - `wsmprovhost.exe` es el proceso que aloja una sesión de **PowerShell remoto (WinRM)** en el destino. Todo lo que cuelga de él se ordenó desde otro equipo, no desde el teclado.
  - El usuario es el de la sesión de red, **adm-jsoler**, y no el usuario del equipo. Por eso tr.exe no aparece en BAM de Lucía y SRUM lo atribuye a adm-jsoler (laboratorios 11 y 12).

## 6. Mapa del movimiento lateral

| # | Origen → destino | Técnica | Cuenta | Hora (UTC) | Origen | Destino | Flecha |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Internet (198.51.100.23) → PC-CONTA03 | Implante (C2 por HTTP) | lferrer | 02/11 09:05:58 en adelante | — | 4688, Run, SRUM (labs 11, 12 y 14) | Continua |
| 2 | Atacante → PC-CONTA03 → FS01 | RDP **vía túnel** | adm-jsoler | 03/11 01:12:31 | Ningún artefacto de cliente | 131, 1149, 21/22 en FS01; 4768/4769 desde .53 en DC01 | Continua con la nota «vía túnel» (la prueba de origen llegará con la memoria) |
| 3 | FS01 → DC01 | `net user` / `net group /domain` (SAMR) | adm-jsoler | 03/11 01:31:09-25 | RunMRU cmd 01:29 (lab 8) | 4624 tipo 3 desde .20, 4720, 4728 | Continua |
| 4 | FS01 → DC01 | PsExec | adm-jsoler | 03/11 01:44:12 | Amcache PsExec64.exe; EulaAccepted 01:44:10 | 4624 tipo 3, 5145 ADMIN$, 4697/7045 PSEXESVC | Continua |
| 5 | DC01 → FS01 | WinRM | adm-jsoler (tipo 9 desde SYSTEM) | 04/11 02:30:05 | 4648, WinRM 6, 4104 | WinRM 91, PowerShell de wsmprovhost, 1102 | Continua |
| 6 | DC01 → PC-CONTA03 | WinRM | adm-jsoler | 04/11 02:33:08 | 4648, WinRM 6, 4104 | 4624, 91, 4688 wsmprovhost → tr.exe | Continua |
| 7 | DC01 → PC-COMER02 | WinRM | adm-jsoler | 04/11 02:35:41 | 4648, WinRM 6, 4104 | 4624, 91, Prefetch WSMPROVHOST y TR | Continua |

Fuera del movimiento lateral, pero en el mismo mapa: la salida de datos PC-CONTA03 → 203.0.113.77 (rclone, 03/11 02:05-03:3x, laboratorio 12).

**Discontinuas:** con estos volcados, ninguna se queda sin pruebas en un extremo. La que está más cerca es la 2: en el origen solo hay una **prueba indirecta**, la IP de origen en FS01 y en DC01, y ningún artefacto propio de PC-CONTA03. Es aceptable dibujarla discontinua hasta el análisis de memoria, siempre que se explique.

**Las horas del libro:** la tabla del 19.3 pone «02:30» para los tres destinos. Los datos precisan 02:30:05, 02:33:08 y 02:35:41, porque el script espera entre un equipo y otro.

## 7. Medidas que habrían cortado el recorrido (tres de estas)

1. **Modelo por niveles para las cuentas de administración:**
   - adm-jsoler, administrador del dominio, tenía sesión RDP abierta en un puesto de trabajo desde el 30/10;
   - su contraseña salió de la memoria de PC-CONTA03 y sirvió para todo lo demás;
   - las cuentas de nivel 0 no deben iniciar sesión en servidores miembro ni en puestos (GPO *Denegar inicio de sesión…*), y hay que añadirlas a **Protected Users**.
2. **Segmentación y filtrado:**
   - Los puestos no necesitan hablar RDP (3389), SMB (445) ni WinRM (5985/5986) con los servidores ni entre sí. Esos puertos solo deberían aceptarse desde un **equipo de salto** de administración, con el cortafuegos de Windows por GPO.
   - La GPO de WinRM tenía `IPv4Filter = *`. Debe limitarse a las IP de administración, o WinRM debe desactivarse en los puestos si no se usa.
3. **Proteger las credenciales en memoria:** Credential Guard y LSA protegida (RunAsPPL) en los puestos. Habrían impedido el `MiniDump` de LSASS del 02/11.
4. **LAPS y cuentas locales distintas:** reduce el valor de cualquier credencial local robada.
5. **Detección:**
   - alertas por 7045/4697 de servicios nuevos en controladores de dominio, por 4648 desde servicios y por tipo 9;
   - alertas por 4624 de tipo 3 de cuentas de dominio en servidores fuera de horario;
   - alertas por `wsmprovhost.exe` con hijos que no sean PowerShell.

## Para profundizar (guía)

| Técnica | Origen | Destino |
| --- | --- | --- |
| PsExec (`-u`) | 4648, Prefetch PSEXEC, EulaAccepted | 4624 tipo 3, 5140/5145 ADMIN$ e IPC$, 7045 PSEXESVC, 7036, Prefetch PSEXESVC |
| Invoke-Command | 4648 (si hay `-Credential`), WinRM 6, 4104 | 4624 tipo 3, WinRM 91 y 169, 400 de wsmprovhost, 4104, hijos de wsmprovhost |
| WMI (`Invoke-WmiMethod`, `wmic /node`) | 4648, Prefetch WMIC | 4624 tipo 3, WMI-Activity 5857/5858, hijos de `WmiPrvSE.exe` |

Cuantas más técnicas compares en el mismo laboratorio, más fácil te resultará reconocerlas en un caso real.

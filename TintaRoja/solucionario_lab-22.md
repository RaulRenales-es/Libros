# Solucionario · Laboratorio 22 (no incluir en lab-22.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK. La imagen es EV-02, la misma de los laboratorios 3 y 21. El paquete no contiene ningún hash ni contraseña: el resumen de cachedump y la prueba de robustez los omiten a propósito, como pide el capítulo.

**1. Sesiones en el momento de la adquisición** (`windows.sessions`, 142 filas, una por proceso):

| Sesión | Usuario | Desde | Procesos |
| --- | --- | --- | --- |
| 0 | Cuentas de servicio | Arranque, **30/10 07:41:22** | `services.exe`, `lsass.exe`, los `svchost.exe`… También dos servicios por usuario de `adm-jsoler` (`cbdhsvc` 4588 y `CDPUserSvc` 3972), creados el 30/10 a las 12:10:34 |
| **2** | **MERIDIANO/adm-jsoler** | **30/10 12:10:32** | `csrss` 2776, `winlogon` 2804, `dwm` 2860, `explorer` 3920, `rdpclip` 4140, `sihost`, `ctfmon`, `SearchHost`, tres `RuntimeBroker`… (18 procesos) |
| 3 | MERIDIANO/lferrer (Console) | **04/11 07:48:51** (sesión de consola nueva tras el cierre de sesión), usuario desde 07:52:31 | `explorer` 4868, `msedgeupdate` 6720, `RuntimeBroker` 7388, Outlook, Edge, Teams, el Bloc de notas con la nota de rescate y la consola del CSIRT |

- **La que no debería estar:** la **sesión 2**, de `adm-jsoler`, un administrador del dominio en el portátil de una contable. Existe desde el **30/10 a las 12:10:32**, cinco días antes de la adquisición, y sigue con su explorador abierto.
- **El tipo:** `Session Type` es `N/A` porque está **desconectada**: ya no tiene asociada la estación `RDP-Tcp#0`. Es lo mismo que mostraba `query user` en el laboratorio 3 (`adm-jsoler`, ID 2, `Desc.`, inactiva 4 días y 22 h).

**2. Relación con los eventos del capítulo 13** (Security de PC-CONTA03):
- **30/10 12:10:31:** 4624 tipo 3 (NLA) desde PC-SIST01 (10.10.20.31).
- **30/10 12:10:33:** **4624 tipo 10**, `LogonId` **0x2B7F41C** (y el vinculado 0x2B7F4A6), con su 4672. Un segundo antes, el 4779 de la sesión de consola de Lucía, desconectada por la entrada de Javier.
- **30/10 12:41:02:** **4779** `RDP-Tcp#0`: Javier cierra la ventana con la X y **desconecta** la sesión.
- **Lo que falta:** el **4634** (o un 4647) del `LogonId` 0x2B7F41C. No hay ninguno ni el 30/10 ni después, y tampoco un 4778 de reconexión. La sesión nunca se cerró, y por eso sus credenciales seguían en LSASS el 02/11 a las 10:15, cuando el atacante lo volcó.

**3. Credenciales de dominio en caché** (`cachedump`): 3 de 10 entradas ocupadas.
- **`adm-truiz`:** Sistemas, al preparar el equipo (16/03/2026).
- **`lferrer`:** la usuaria.
- **`adm-jsoler`:** el RDP del 30/10. Cualquier inicio de sesión interactivo deja su DCC2, también el remoto.

  `soporte.ti`, la cuenta que creó el atacante, no aparece porque nunca inició sesión en este equipo.

**4. Prueba de robustez.**
- **Tiempo disponible:** del volcado de LSASS (**02/11 10:15:33**) al primer uso de `adm-jsoler` en FS01 (**03/11 01:12:31**) pasaron **14 h 57 min**.
- **Resultado de la prueba:** con el **DCC2**, un diccionario público (`rockyou.txt`) y reglas corrientes (best64 más años y símbolos), la contraseña cayó en **11 min 08 s** en una sola GPU de consumo, tras probar el 0,47 % del espacio.
- **La ventaja del atacante:** no necesitaba el DCC2. Tenía el **hash NT** del volcado de LSASS, que se ataca miles de veces más rápido. Con el mismo diccionario y las mismas reglas, el acierto llega en **una fracción de segundo**. El DCC2 da una cota superior muy holgada.
- **Respuesta:** **sí**, con muchísimo margen. Encaja con lo que se vio en el capítulo 13: doce fallos contra `administrador` y después `adm-jsoler` **al primer intento**.
- **Conclusión para el informe**, con nombre de control y no de persona:
  - la política de contraseñas permitía una contraseña de dominio construida como *nombre de la empresa + año + símbolo* en una cuenta de Domain Admins, y la daba por buena (14 caracteres, tres tipos);
  - una cuenta de nivel 0 se usaba en un puesto de usuario (sin modelo por niveles);
  - no había límite de tiempo para las sesiones desconectadas;
  - LSASS no tenía protección: el volcado con `comsvcs.dll` funcionó, así que no había Credential Guard, RunAsPPL ni la regla ASR.

**5. Mutex.**
- **Nombre:** `TR-7f3a91`, con tipo `Mutant`. El prefijo `Global\` del código equivale a `\BaseNamedObjects\` y Volatility muestra solo el nombre del objeto.
- **Procesos que lo tienen abierto:** **solo dos**, el **6720** `msedgeupdate.exe` (handle 0x1a8) y el **7388** `RuntimeBroker.exe` (handle 0x2c4).
- **Es el mismo objeto:** los dos handles apuntan al **mismo objeto del núcleo** (offset `0xb30c4d2a7f60`). El implante lo creó y el proceso inyectado lo abrió o lo heredó.
- **Lo que no es:** ningún otro proceso de los 146 tiene un mutex con ese nombre. Los demás mutantes son los habituales de Windows y de las aplicaciones (`SM0:…:WilStaging_02`, `ZonesCounterMutex`, `Outlook Running Mutex`, `OneDrive_Instance_Mutex_lferrer`…).

**6. Configuración del implante.**
- **Dónde está en claro:** en el **7388** aparece como JSON, en la dirección 0x1f0b2e15318:
  - `"c2":["https://update-msedge-cdn.example/api/v2/beat"]`, `"ip":"198.51.100.23"`, `"port":443`;
  - `"ua":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) EdgeUpdate/1.3.187"`;
  - **`"sleep":45`, `"jitter":20`**: un latido cada 45 s ± 20 %;
  - `"mutex":"Global\\TR-7f3a91"`, `"inject":"…RuntimeBroker.exe --background"`, `"proxy":"socks5"`;
  - `"kill":"2026-12-31"`, una fecha de autodesactivación;
  - `"id":"c03-4c44d9a890eb"`, el identificador de esta víctima.
- **En el 6720 la configuración está cifrada:** solo aparece `cfg blob: %u bytes, xor/rc4`. Sí están en claro el agente de usuario, `/api/v2/beat`, los comandos y el mutex en UTF-16. Además hay cadenas de la técnica de inyección: `migrate: CreateProcessW suspended -> WriteProcessMemory -> SetThreadContext -> ResumeThread` y `NtUnmapViewOfSection`, que confirman el vaciado de procesos del laboratorio 21.
- **Lección:** la configuración se descifra **en memoria** porque el programa la necesita. En el disco o en la imagen del ejecutable no se habría visto.
- **Cruce:** el intervalo encaja con netscan (laboratorio 21). Los intentos fallidos después de las 09:00 salen cada 57-75 s, que son los 45 s ± 20 % más los 21 s que Windows espera un SYN sin respuesta.

**7. `l.dmp` en filescan.** **No aparece.** Tampoco `nc64.exe` ni `rcl.exe`.
- **Qué fue `l.dmp`:** se creó el **02/11 a las 10:15:33** (54.113.433 bytes) y después se borró ($MFT, laboratorio 4: entrada no en uso).
- **Por qué no está:** la memoria refleja el estado del **04/11 a las 11:20**. Los objetos de fichero de un fichero borrado dos días antes se liberaron hace mucho.
- **Su ausencia no prueba nada.** La prueba del volcado está en el disco y en los eventos: el 4688 de `rundll32 … MiniDump 712`, el Prefetch de `RUNDLL32`, la `$MFT` y SRUM (54.113.433 bytes escritos por `rundll32.exe`).
- **El contraste del mismo volcado:**
  - `\Users\lferrer\AppData\Local\Temp\pme1A2B.tmp`, el controlador de WinPmem que se borró **minutos antes**, **sí** aparece;
  - también `\Windows\Temp\tr.exe` (ejecutado 9 horas antes) y las notas `LEEME_TINTAROJA.txt` y los `.tinta` que Lucía tenía a la vista.
  
  Lo reciente queda y lo antiguo desaparece.

**8. Regla YARA.**
- **Solución de referencia:** la del capítulo.
  - **Sobre los dos ficheros de cadenas:** `yara regla.yar L22_EV02_cadenas_PID6720_PID7388.txt` → coincide, y `yara regla.yar L22_referencia_limpia_cadenas.txt` → no coincide.
  - **Con vadyarascan:** coincide en los procesos **6720** (7 coincidencias: `$c2`, `$ua`, dos de `$cmd1`, dos de `$cmd2` y `$mutex` en UTF-16) y **7388** (11 coincidencias, contando las del JSON de configuración). En ningún otro proceso, y en 0 de la memoria de referencia.
- **Reglas de alumno que deben fallar la prueba de la referencia limpia:**
  - una regla solo con `"beat"`, `"tunnel"`, `"socks"` o `"EdgeUpdate"`: la referencia contiene `beat`, `tunnel`, `socks`, `proxy` y `Microsoft EdgeUpdate/1.3.195.31`, porque las tiene el actualizador legítimo;
  - una regla con `"RuntimeBroker.exe"` o `"--background"` sin más condiciones: la ruta de RuntimeBroker está en cualquier memoria.
- **Lo que hace buena la regla:** combina indicadores específicos (el mutex exacto, el agente de usuario con su versión exacta y la ruta `/api/v2/beat`) y exige dos de ellos cuando ninguno basta solo.
- **Mejoras razonables:**
  - añadir `$cfg = "\"proxy\":\"socks5\""`;
  - añadir `$mig = "CreateProcessW suspended"`;
  - añadir una condición de tamaño o de cabecera MZ si se aplica a ficheros del disco (`uint16(0) == 0x5A4D and filesize < 1MB`).

**9. Indicadores para el ISAC, por la pirámide del dolor** (de la base a la cúspide):

| Nivel | Indicador | Fuente |
| --- | --- | --- |
| Hashes | Implante H-01 (SHA-256 `917a93c6…ee53`), `tr.exe` H-03 (`b0320fa2…3ace`), rclone H-02 (`00d79561…c189`), `health.exe` H-04, `wds.exe` H-05, LNK H-06 | Amcache, disco |
| IP | 198.51.100.23 (C2 y descargas), 203.0.113.77 (WebDAV de exfiltración), 203.0.113.45 (servidor del correo de phishing) | Memoria (netscan), navegador, rclone.conf, cabeceras |
| Dominios | `update-msedge-cdn.example` (C2), `ediciones-atalaya.example` (correo), `atalaya-docs.example` (descarga del ZIP) | Memoria, correo, navegador |
| Artefactos de red y del equipo | URL `/api/v2/beat` (y `/api/v2/cfg`, `/api/v2/res`); agente `…EdgeUpdate/1.3.187`; **mutex `Global\TR-7f3a91`**; ruta `C:\ProgramData\EdgeUpdate\msedgeupdate.exe`; Run `EdgeUpdateCore`; tarea `SysHealthCheck`; servicio `WinDefendSync`; `RuntimeBroker.exe --background` hijo de un proceso no del sistema; máquina `DESKTOP-TR7A91K` y MAC `08:00:27:5e:1c:4a`; `X-Mailer: PHPMailer 6.9.1` | Memoria, registro, tareas, servicios, LNK, correo |
| Herramientas | Implante propio con proxy SOCKS5 e inyección (regla YARA `TintaRoja_Implante_Memoria`); rclone renombrado `rcl.exe`; PsExec; `comsvcs.dll` MiniDump; nc64 | Memoria, disco, eventos |
| TTP | T1566.001 (adjunto de phishing), T1204.002, T1059.001, T1547.001, T1055.012 (vaciado de procesos), T1003.001, T1090 (proxy SOCKS) con T1021.001 (RDP), T1021.002/T1569.002 (PsExec), T1021.006 (WinRM), T1053.005, T1543.003, T1567/T1048 (exfiltración por WebDAV), T1486, T1490 (intento), T1070.001 | Todo el caso |

- **Para la cooperación con otras organizaciones,** los más valiosos son los de arriba: el **mutex**, el **agente de usuario**, la **ruta del C2**, `DESKTOP-TR7A91K` y la **regla YARA**. Son los que coincidieron en Distribuidora Cantábrica y en Levante Offset. Las IP y los hashes se incluyen, pero caducan en horas.

**Para profundizar (respuesta esperada).**
- **Con RunAsPPL (`HKLM\SYSTEM\CurrentControlSet\Control\Lsa\RunAsPPL` = 1) y reinicio:** `rundll32.exe comsvcs.dll, MiniDump <PID de lsass> …` falla con acceso denegado y el fichero de volcado queda vacío o no se crea. Un proceso no protegido no puede abrir LSASS con `PROCESS_VM_READ`.
- **Eventos que quedan:**
  - el 4688 del intento, que sigue registrándose;
  - en `Microsoft-Windows-CodeIntegrity/Operational`, un **3033** o **3063** si se intenta cargar en LSASS un módulo no firmado adecuadamente;
  - con la regla ASR de protección de LSASS, un evento **1121** de Defender (bloqueo).

  El arranque de LSASS como protegido queda en el evento **12** de `Wininit` en System.
- **Con Credential Guard:** el hash NT ni siquiera está en LSASS (lo guarda `LsaIso.exe` en VTL1). Un volcado solo daría material inútil.

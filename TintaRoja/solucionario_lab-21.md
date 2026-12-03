# Solucionario · Laboratorio 21 (no incluir en lab-21.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK en los ocho volcados. MANIFIESTO.txt indica Volatility 3 Framework 2.7.0 y la tabla de símbolos de `ntkrnlmp.pdb` de la build 26100.7019. La imagen es la misma EV-02 del laboratorio 3 (SHA-256 `e3643faf…b437`).

**1. Versión y hora.**
- **Sistema:** `Major/Minor 15.26100` y `NtMajorVersion 10`, `NtMinorVersion 0`: Windows 11 24H2 (build 26100), x64 (`Is64Bit True`, `MachineType 34404` = AMD64), con 8 procesadores lógicos.
- **Coherencia:** el `DTB 0x1ad000` coincide con el `CR3: 0x00001AD000` del registro de WinPmem (laboratorio 3). Es la misma adquisición.
- **Hora:** `SystemTime 2026-11-04 11:21:47`. Es la hora del reloj del equipo, que iba **2 s adelantado**, así que son las **11:21:45 UTC**.
- **Por qué no es 11:20:04:** WinPmem empezó a las 11:20:04 y terminó a las 11:27:36 (reloj del equipo). `SystemTime` sale de la estructura `KUSER_SHARED_DATA` y refleja el instante en que se copió **esa página**, no el inicio de la adquisición. Una imagen de memoria no es una foto instantánea: es una copia de siete minutos de un sistema que seguía funcionando.

**2. pslist frente a psscan.**
- **Recuento:** pslist tiene **146** procesos y psscan **166** estructuras EPROCESS.
- **Diferencia:** los **20** procesos que solo están en psscan tienen **todos** `ExitTime`, es decir, son procesos **terminados** cuya estructura aún no se había sobrescrito. **No hay procesos ocultos:** todo lo que está en psscan sin hora de fin también está en pslist.
- **Los terminados cuentan la historia:**

| PID | Proceso | Inicio | Fin | Interpretación |
| --- | --- | --- | --- | --- |
| 3288 | msedgeupdate.exe | 02/11 09:05:58 | 03/11 07:55:15 | Implante de la sesión del lunes, muere con el cierre de sesión de las 07:55:14 |
| 5904 | msedgeupdate.exe | 03/11 07:58:30 | 04/11 07:48:49 | Implante de la sesión del martes, muere con el cierre de las 07:48:47 |
| 6408 | wsmprovhost.exe | 04/11 02:33:09 | 02:59:13 | Sesión WinRM desde DC01 (laboratorio 19) |
| 7240 | tr.exe | 02:33:14 | 02:39:19 | El ransomware: termina justo después del último renombrado (02:39:17.99, laboratorio 6) |
| 7300 / 7436 | cmd.exe / conhost.exe | 02:33:40 | 02:33:40 | El intento de `wmic shadowcopy delete`, que dura 0,2 s porque WMIC no existe |
| 7820 | LogonUI.exe | 07:48:52 | 07:52:33 | Pantalla de inicio tras el cierre de sesión de Lucía |
| 4812 | userinit.exe | 07:52:32 | 07:52:58 | Inicio de sesión de Lucía: termina tras lanzar explorer.exe |
| 6168 | MicrosoftEdgeU (Wow64) | 10:52:13 | 10:52:19 | El actualizador **legítimo** de Edge, lanzado por el Programador de tareas |
| 7696 | WmiPrvSE.exe | 09:31:07 | 09:36:07 | Proveedor WMI que termina por inactividad |
| 8212-8396 | tzutil, hostname, whoami, findstr, query, quser, manage-bde, NETSTAT, tasklist | 11:15:09-11:16:12 | | Los comandos del estado previo del CSIRT (laboratorio 3) |

- **Lección:** psscan no solo destapa procesos ocultos. También recupera procesos que ya terminaron, como `tr.exe`, con su hora exacta de fin, que ninguna otra fuente da.

**3. Jerarquía anómala (pstree).**
- **`msedgeupdate.exe` (PID 6720), hijo de `explorer.exe` (4868), en `C:\ProgramData\EdgeUpdate\`.** Arranca a las 07:52:41, ocho segundos después de `explorer.exe`: es la clave Run `EdgeUpdateCore` (capítulo 18). El actualizador real de Edge se llama `MicrosoftEdgeUpdate.exe`, vive en `C:\Program Files (x86)\Microsoft\EdgeUpdate\` y lo lanza el Programador de tareas (el PID 6168 terminado de psscan es el ejemplo bueno). **Ruta incorrecta y nombre parecido.**
- **`RuntimeBroker.exe` (PID 7388), hijo de `msedgeupdate.exe` (6720).** Según la tabla del capítulo, `RuntimeBroker.exe` es siempre hijo de `svchost.exe` (en este equipo, el `svchost.exe -k DcomLaunch`, PID 868). Hay otros **ocho** RuntimeBroker en la imagen (tres en la sesión 2 y cinco en la sesión 3) y todos cuelgan del 868. El 7388 es el único con un padre distinto. **Padre incorrecto.**
- **Lo que parece raro y no lo es:**
  - `explorer.exe` 4868 y 3920 no tienen padre en la lista (4812 y 3816). Es normal: `userinit.exe` termina después de lanzarlos (4812 aparece terminado en psscan).
  - `csrss.exe` y `winlogon.exe` cuelgan de PID inexistentes (604, 2760, 1160): son copias de `smss.exe` que terminan.
  - `cmd.exe` 8124, `conhost.exe` 8132 y `winpmem_mini_x64.exe` 8452 son la consola y la herramienta del CSIRT (laboratorio 3). `winpmem` aparece porque se estaba ejecutando mientras se copiaba la memoria.
- **Lo que no es una anomalía de jerarquía pero sí un hallazgo:** la **sesión 2** completa de `MERIDIANO\adm-jsoler` (winlogon 2804, explorer 3920, rdpclip 4140…), creada el **30/10 a las 12:10:32** y viva cinco días después. Es el tema del capítulo 22.

**4. Líneas de comandos.**
- **6720:** `"C:\ProgramData\EdgeUpdate\msedgeupdate.exe"`, sin argumentos. Es exactamente el valor de la clave Run.
- **7388:** `"C:\Windows\System32\RuntimeBroker.exe" --background`.
- **Lo que no corresponde:** `--background`. Todos los RuntimeBroker legítimos tienen `C:\Windows\System32\RuntimeBroker.exe -Embedding`, porque los lanza DCOM. El argumento lo puso el implante al crear el proceso. Aparece también en su configuración (`"inject":"…RuntimeBroker.exe --background"`, pregunta 7).
- **Cruce con los eventos:** el 4688 de PC-CONTA03 de las 07:52:44.73 (laboratorios 14 y 19) muestra el mismo proceso con `ParentProcessName` `C:\ProgramData\EdgeUpdate\msedgeupdate.exe` y la misma línea de comandos. La memoria y el registro de seguridad dicen lo mismo.

**5. Conexiones externas (netscan).**
- **Conexión principal:** `10.10.20.53:50122 → 198.51.100.23:443`, **ESTABLISHED**, PID **7388**, creada a las **07:52:47**, tres segundos después del propio proceso. Es la única conexión establecida hacia fuera de toda la imagen.
- **Antes de la inyección:** `10.10.20.53:50108 → 198.51.100.23:443`, CLOSED, PID **6720**, a las 07:52:42. El implante contacta primero desde su propio proceso y, una vez inyectado, la comunicación pasa al 7388. Es el mismo cambio que ve SRUM (laboratorio 12): hasta las 07:00 el tráfico es de `msedgeupdate.exe` y desde las 08:00, de `RuntimeBroker.exe`.
- **Latidos fallidos:** ocho conexiones CLOSED y una **SYN_SENT** (50417, 11:21:39) del 7388 hacia 198.51.100.23:443, cada 57-75 s. Es el latido de 45 s ± 20 % más los 21 s de espera de un SYN sin respuesta: la red del puesto estaba cortada en el conmutador desde las 09:00. La de las **11:15:52 (puerto 50388)** es la que el `netstat` del CSIRT vio en SYN_ENVIADO a las 11:15:58. La 50122 sigue «establecida» porque, sin tráfico en ella, nadie ha notado que el otro extremo ya no responde.
- **Ruido normal:** los SYN y CLOSED de `System` (445) y `lsass.exe` (389 y 88) hacia DC01 son el equipo intentando hablar con su controlador de dominio sin red. El par 127.0.0.1:49702/49703 es comunicación interna de `ms-teams.exe` (5568).
- **Dónde apareció antes 198.51.100.23:**
  - capítulo 3: `netstat` del estado previo;
  - capítulos 14 y 16: `s.ps1` y `eu.bin` se descargaron de esa IP (4104 de PowerShell e historial de Edge);
  - capítulo 12: SRUM (tráfico del implante);
  - capítulo 22: la IP del dominio de mando y control `update-msedge-cdn.example`.

**6. malfind.**

| PID | Proceso | Región | Protección | Páginas | Inicio | Valoración |
| --- | --- | --- | --- | --- | --- | --- |
| 7388 | RuntimeBroker | 0x1f0b2e10000-0x1f0b2e5afff | PAGE_EXECUTE_READWRITE, privada (VadS) | 75 (300 KB) | **`4d 5a` (MZ)**, `e_lfanew` 0xF8 | **Ejecutable completo inyectado** |
| 7388 | RuntimeBroker | 0x1f0b2bd0000-0x1f0b2bd0fff | PAGE_EXECUTE_READWRITE, privada | 1 | Prólogo de función x64 (`mov [rsp+8], rbx; push rdi; sub rsp, 0x20…`) | **Cargador**: el `mov rax, 0x1f0b2e10e10` (`48 b8 10 0e e1 b2 f0 01…`) apunta dentro de la región MZ, a su punto de entrada |
| 7316, 7340 | msedge.exe (renderer) | 64 páginas | PAGE_EXECUTE_READWRITE | 64 | `movabs r10, …; jmp r10; int3…` | **Falso positivo**: trampolines del compilador JIT de JavaScript (V8) |
| 5704 | msedgewebview2 (Teams) | 64 páginas | PAGE_EXECUTE_READWRITE | 64 | El mismo patrón V8 | **Falso positivo** (JIT) |
| 3412 | MsMpEng.exe | 16 páginas | PAGE_EXECUTE_READWRITE | 16 | Código corto sin cabecera | **Falso positivo**: el emulador de Defender genera código en tiempo de ejecución |

- **Cómo se descartan los falsos positivos:** son procesos que compilan código en tiempo de ejecución, sus regiones no tienen cabecera PE, el patrón es el de V8 en todos los renderers y no hay nada más anómalo en ellos (padre, ruta y línea de comandos correctos, sin conexiones raras).
- **Técnica más probable: vaciado de procesos (*process hollowing*) o una variante de inyección de un ejecutable completo en un proceso creado suspendido.** Lo indican:
  - el padre del 7388 es el propio implante, que lo **creó** 3,6 s después de arrancar. No se inyectó en un proceso que ya existía;
  - la región contiene un **PE completo** en memoria privada, no respaldada por fichero, y un pequeño cargador que salta a su punto de entrada;
  - el argumento `--background`, que solo tiene sentido si el creador controla la línea de comandos;
  - el nombre, la ruta y la imagen en disco son los del `RuntimeBroker.exe` legítimo, que es justo lo que busca la técnica.
- **Lo que no encaja:** una DLL clásica (aparecería en `dlllist` con una ruta rara) o un simple shellcode (no habría cabecera MZ).
- **Cómo confirmarlo:** `windows.hollowprocesses` (o `windows.dlllist` y la comparación de la imagen del PEB con el fichero en disco) y el análisis estático de la región volcada.

**7. Cadenas del PID 7388.**
- **Funcionalidad de túnel:** `socks5`, `tunnel_open`, `tunnel_close`, y las cadenas de formato `socks5: bind %s:%u`, `tunnel_open %u -> %s:%u` y `tunnel_close %u`. El implante abre un **proxy SOCKS5** y túneles hacia direcciones y puertos que le indica el operador.
- **Latido:** `beat`, `/api/v2/beat`, `beat ok %u` y `beat fail %u, retry %u`, que coinciden con los intentos fallidos cada minuto de netscan.
- **Configuración en claro** (el JSON de la dirección 0x1f0b2e15318):
  - URL `https://update-msedge-cdn.example/api/v2/beat`, IP 198.51.100.23, puerto 443;
  - agente de usuario `Mozilla/5.0 (Windows NT 10.0; Win64; x64) EdgeUpdate/1.3.187`;
  - `"sleep":45`, `"jitter":20`;
  - mutex `Global\TR-7f3a91` (también en UTF-16);
  - `"inject"` con la ruta de `RuntimeBroker.exe --background` y `"proxy":"socks5"`.
  
  Es el material del laboratorio 22.
- **Otras:** `Software\Microsoft\Windows\CurrentVersion\Run` y `EdgeUpdateCore` (su persistencia), `cmd.exe /c ` (ejecución de comandos), y las API de WinHTTP y Winsock (`socket`, `connect`, `select`, `recv`, `send`), propias de un proxy.
- **¿Confirman el túnel del RDP a FS01?** **Confirman la capacidad, no la sesión concreta.**
  - El RDP a FS01 desde 10.10.20.53 fue el 03/11 a la 01:12, y lo sirvió la instancia del implante de aquel momento: el PID 3288, que terminó el 03/11 a las 07:55 y del que solo queda la estructura en psscan. En la memoria del 7388 no hay rastro de `10.10.20.20:3389`, y no tiene por qué haberlo.
  - La conclusión del capítulo 13 queda **probada por la suma**:
    - el equipo origen del RDP fue PC-CONTA03 (10.10.20.53);
    - PC-CONTA03 no tiene ningún rastro del cliente RDP (laboratorio 19);
    - el nombre de equipo del cliente fue `DESKTOP-TR7A91K` (laboratorio 20);
    - el implante de PC-CONTA03 tiene un proxy SOCKS5 y comandos de túnel.

**8. Tabla memoria-disco.**

| Hallazgo en memoria | Confirmación en disco o en eventos | Lab |
| --- | --- | --- |
| `msedgeupdate.exe` 6720, hijo de explorer 4868, 07:52:41 | Clave Run `EdgeUpdateCore`; Prefetch `MSEDGEUPDATE.EXE` (última 04/11 07:52:41); 4688 de las 07:52:41 | 18, 10, 14 |
| Ruta `C:\ProgramData\EdgeUpdate\msedgeupdate.exe` | `$MFT` con timestomping (2023-06-14); Amcache H-01 compilado el 27/10; Shimcache de memoria | 4, 11 |
| Implantes anteriores 3288 y 5904 (psscan) | 4688 del 02/11 09:05:58 y 03/11 07:58:30; cierres de sesión (4647) del 03/11 07:55 y 04/11 07:48 | 14, 13 |
| `RuntimeBroker.exe` 7388, hijo de 6720, `--background` | 4688 de las 07:52:44.73 con el mismo padre y la misma línea de comandos | 14, 19 |
| Región RWX con MZ y cargador en 7388 | **Solo en memoria** | 21 |
| 50122 → 198.51.100.23:443 del 7388 (y 50108 del 6720) | `netstat` del estado previo; descarga de `s.ps1`/`eu.bin` desde esa IP (4104, historial de Edge); SRUM (msedgeupdate → runtimebroker) | 3, 14, 16, 12 |
| Latidos fallidos tras las 09:00 | Corte de red del puesto en el conmutador a las 09:00 (anotación del estado previo); SYN_ENVIADO del `netstat` | 3 |
| `socks5`, `tunnel_open`, `tunnel_close` | RDP a FS01 desde 10.10.20.53 sin cliente RDP en PC-CONTA03; `DESKTOP-TR7A91K` | 13, 19, 20 |
| `tr.exe` 7240 (02:33:14-02:39:19), hijo de `wsmprovhost.exe` 6408 | Prefetch `TR.EXE`, diario `$J` (renombrados 02:33:44-02:39:17), WinRM | 6, 10, 19 |
| Sesión 2 de `adm-jsoler` desde el 30/10 12:10 | 4624 tipo 10 y 4779 sin 4634 ni 4647 | 13, 22 |

**Para profundizar (respuesta esperada).** En una máquina virtual con Edge, malfind suele marcar los renderers de Edge (JIT de V8, `movabs r10 / jmp r10`), a veces `MsMpEng.exe` y algún proceso .NET. Se descartan así:
- no tienen cabecera PE;
- el patrón es el conocido del JIT;
- el proceso tiene un padre, una ruta y una firma correctos;
- no hay nada más anómalo en el proceso ni en su red.

Si se vuelca la región y se pasa por YARA o por un antivirus, no hay coincidencias.

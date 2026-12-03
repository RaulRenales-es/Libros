# Solucionario · Laboratorio 7 (no incluir en lab-07.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK y los hashes coinciden con MANIFIESTO.txt. El CSV de RECmd tiene 224 filas.

**1. Colmenas sucias.**
- **SYSTEM: sucia.** La secuencia primaria (0x3A41) no coincide con la secundaria (0x3A2F). La cabecera se escribió por última vez el **02/11 a las 08:51:47**. Desde entonces todo quedó en los registros de transacciones, porque el equipo **no se reinició** entre el 30/10 y el apagado brusco del CSIRT.
  - Se aplicaron 18 entradas de `SYSTEM.LOG1`.
  - `SYSTEM.LOG2` solo tenía entradas anteriores, que se omitieron.
- **SOFTWARE: sucia.** Su cabecera es del 01/11 a las 22:31:58, del final de la instalación de KB5068861. Se aplicaron 11 entradas de `SOFTWARE.LOG1` y 14 de `SOFTWARE.LOG2`.
- **SAM: limpia.** Las dos secuencias son 0x1C6.
- **Qué se habría perdido sin las transacciones:** todo lo escrito desde el 01-02/11 hasta el apagado del CSIRT (11:56 del 04/11). Es decir, **todo el ataque sobre este equipo, la sesión de Lucía del miércoles y la propia respuesta al incidente**. El registro de carga lista:
  - la clave BAM de lferrer actualizada a las 07:52:41 (el implante arrancando, laboratorio 11);
  - el servicio `pmem` del 04/11 a las 11:20:07. Es la huella de WinPmem, de la propia adquisición (laboratorio 3);
  - el pendrive SanDisk del CSIRT (11:18:51);
  - el perfil de lferrer actualizado en su inicio de sesión de las 07:52:31;
  - la versión intermedia de BAM del 03/11 a las 03:40:09 (fin de rcl.exe) y las firmas de Defender (11:51).
  Sin ellas, el informe no podría mostrar con el registro qué cambió la adquisición.
- **Por qué está sucia:** el equipo se apagó en caliente. Por eso los `.LOG1` y `.LOG2` se adquirieron junto a las colmenas y se repararon **sobre una copia**.

**2. Conjunto de control activo.** `Select\Current` = 1, es decir, **ControlSet001**. `Default` y `LastKnownGood` también valen 1, y `Failed`, 0. No existe ControlSet002.

**3. Nombre, versión e instalación.**
- **Nombre:** `PC-CONTA03` (`ComputerName` y `Tcpip\Parameters\Hostname`).
- **Versión:** Windows 11 Pro 24H2, compilación **26100.7019** (`CurrentBuild` 26100 + `UBR` 7019; edición `Professional`, `DisplayVersion` 24H2).
- **Instalación:** `InstallDate` = **1773652364**. Es tiempo Unix, es decir, segundos desde el 01/01/1970 00:00:00 UTC, guardados como REG_DWORD. Corresponde al **16/03/2026 09:12:44 UTC** (10:12:44 hora de Valencia).
  - `InstallTime` (FILETIME 134.181.259.640.000.000, intervalos de 100 ns desde 1601) da la misma fecha.
  - No hay subclaves `Setup\Source OS`, así que no hubo actualizaciones de versión posteriores.
- **Trampa:** `ProductName` dice **«Windows 10 Pro»**.

**4. Zona horaria.**
- **Zona:** `TimeZoneKeyName` = **Romance Standard Time**.
- **Desfase:** `Bias` = 4294967236, que como entero con signo es **-60**. El signo está invertido: UTC = hora local + Bias, así que es **UTC+1**. El cambio de hora está activo (`DynamicDaylightTimeDisabled` = 0 y `DaylightBias` = -60).
  - **Noviembre de 2026:** UTC+1 (CET), porque el horario de verano terminó el 25/10.
  - **Agosto:** **UTC+2** (CEST).
- **`StandardStart` y `DaylightStart`** codifican las reglas: el último domingo de octubre a las 3:00 y el último domingo de marzo a las 2:00.

**5. Red, dominio y último apagado.**
- **Red:** IP fija **10.10.20.53/24** (`EnableDHCP` = 0), puerta de enlace 10.10.20.1, DNS 10.10.20.10 (DC01). El adaptador Wi-Fi no tiene concesión.
- **Dominio:** **meridiano.local** (`Domain` y `NV Domain`). NetworkList lo confirma con el perfil «meridiano.local» de categoría DomainAuthenticated. Su `DateLastConnected` es 30/10 08:41:30 en **hora local**, es decir, 07:41 UTC: el último arranque del equipo, el viernes 30/10 por la mañana.
- **Último apagado ordenado:** `ShutdownTime` = **29/10/2026 16:04:12 UTC** (17:04 en Valencia), el jueves al acabar la jornada. El equipo arranca el 30/10 a las 07:41 y **no vuelve a reiniciarse**: la actualización KB5068861 del 01/11 quedó pendiente de reinicio (laboratorio 6).
  - El apagado brusco del CSIRT de las 11:56 del 04/11 **no** queda reflejado, como explica el capítulo.
  - Por eso la sesión RDP desconectada de adm-jsoler del 30/10 seguía viva en la memoria el 04/11 (laboratorios 3 y 22).
  - Consecuencia práctica: la Shimcache de la colmena SYSTEM no se escribe desde el 29/10, así que no contiene nada del ataque. En el laboratorio 11 se trabaja con la Shimcache extraída de la memoria.

**6. Cuentas locales y perfiles.**

| RID | Cuenta | Estado | Último inicio | Observación |
| --- | --- | --- | --- | --- |
| 500 | Administrador | Deshabilitada | Nunca | Integrada |
| 501 | Invitado | Deshabilitada | Nunca | Integrada |
| 503 | DefaultAccount | Deshabilitada | Nunca | Integrada |
| 504 | WDAGUtilityAccount | Deshabilitada | Nunca | Integrada |
| 1001 | tecnico | Deshabilitada | 16/03/2026 10:12:41 | Cuenta de despliegue de Sistemas, 4 inicios |

**Perfiles de dominio** (ProfileList, con un SID de dominio terminado en RID de usuario):
- **lferrer (-1104):** última carga el 04/11 a las 07:52:30 y última descarga el 04/11 a las 07:48:51. Lucía **cerró la sesión** al ver que sus ficheros no se abrían (estaba abierta y bloqueada desde la tarde anterior) y volvió a entrar cuatro minutos después. No fue un reinicio: `ShutdownTime` no cambia.
- **adm-jsoler (-1108):** perfil creado el **30/10 a las 12:10:36-41**, sin `LocalProfileUnloadTime`. **El perfil nunca se descargó**, lo que cuadra con la sesión desconectada que vio el laboratorio 3.
- El perfil `C:\Users\tecnico` es local, no de dominio.

**7. Administradores (alias 544, `00000220`).**

| SID | Identidad |
| --- | --- |
| `S-1-5-21-1180654217-2295104812-3966147031-500` | Administrador local (deshabilitada) |
| `S-1-5-21-1180654217-2295104812-3966147031-1001` | tecnico, local (deshabilitada) |
| `S-1-5-21-2847310981-3349218741-1928374650-512` | MERIDIANO\Domain Admins (RID 512 = grupo) |
| `S-1-5-21-2847310981-3349218741-1928374650-1104` | **MERIDIANO\lferrer** (RID de usuario: administradora individual) |

- **Cómo distinguirlos:** el prefijo del SID local es el de la SAM, y el de dominio, el de ProfileList. RID 512 es un grupo bien conocido, y 1104 es el de lferrer en ProfileList.
- **En la práctica,** con las cuentas locales deshabilitadas, administran el equipo Domain Admins y lferrer, como recoge la ficha del capítulo.

**8. Malas prácticas.**
1. **Una usuaria normal es administradora local** (lferrer). Todo lo que se ejecutó con su sesión pudo, por ejemplo, volcar LSASS.
2. **Un administrador del dominio inició sesión interactiva (RDP) en un puesto de usuario y dejó la sesión abierta** (perfil adm-jsoler sin descarga). Sus credenciales quedaron en la memoria de un equipo de nivel bajo. Es lo que el atacante aprovechó (capítulo 22).

Otras debilidades válidas como respuesta adicional:
- LSASS sin protección (`RunAsPPL` y Credential Guard ausentes);
- sin Windows LAPS;
- Escritorio remoto habilitado en un puesto (`fDenyTSConnections` = 0);
- `CachedLogonsCount` = 10;
- BitLocker desactivado (capítulo 2).

Un detalle que corrobora la historia de Javier: `Kyocera TASKalfa 3554ci KX`, su servicio `KyoceraKXService` y la entrada Run `KyoceraStatusMonitor` se instalaron el **30/10 a las 12:13**, tres minutos después de que se creara el perfil de adm-jsoler.

**Para profundizar.** `ProductName` dice «Windows 10 Pro» porque Microsoft mantuvo el valor por compatibilidad: muchas aplicaciones comprobaban la cadena, y Windows 11 conserva la versión del núcleo 10.0. Regla para el cuaderno: **la versión se identifica por `CurrentBuild` (≥ 22000 → Windows 11; 26100 → 24H2) junto con `DisplayVersion` y `UBR`, nunca por `ProductName` ni por `ReleaseId` (congelado en 2009)**.

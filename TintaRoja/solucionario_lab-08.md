# Solucionario · Laboratorio 8 (no incluir en lab-08.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK. Con transacciones hay 23 ShellBags; sin ellas, 13.

**1. Con y sin transacciones.**
- **Sin transacciones** solo aparecen las 13 carpetas del historial legítimo de Javier (22/09 y 14/10): `C:\Scripts`, `Program Files\Veeam`, `\\BKP01\Logs`, Herramientas de Windows, `D:\Compartido` y `Administracion`. Su `LastInteracted` más reciente es del 14/10.
- **No aparece nada del 03/11.** Desaparecen diez entradas: Ediciones, Atalaya_Especial_Elecciones, Planificacion, Nominas, Bancos, Clientes, las dos búsquedas, `C:\Windows` y `C:\Windows\Temp`. Además, `Compartido`, `Administracion` y `C:` muestran su última interacción de octubre en lugar de la del 03/11.
- **Por qué:** `UsrClass.dat` solo se escribió en disco al cargar el perfil (03/11 01:12:44, diario del laboratorio 5). Todo lo que el atacante hizo en el Explorador estaba en `UsrClass.dat.LOG1` y `.LOG2`. Sin ellos, **la sesión del atacante sería invisible** y la conclusión sería falsa («la cuenta no abrió carpetas del servidor desde octubre»).

**2. Carpetas de `D:\Compartido` abiertas el 03/11, en orden** (horas UTC):

| Hora | Carpeta | De dónde sale |
| --- | --- | --- |
| 01:14:02 | `D:\Compartido` | `LastInteracted`; coincide con el `LastWriteTime` de la clave de `D:` (Compartido es su elemento MRU 0) |
| 01:15:11 | `Ediciones` | `FirstInteracted` = `LastInteracted`. Su clave cambió después (01:18:04) por la búsqueda |
| 01:16:37 | `Ediciones\Atalaya_Especial_Elecciones` | `LastWriteTime` de su clave (sin hijos) |
| 01:20:05 | `Planificacion` | Ídem |
| 01:21:58 | `Administracion` | `LastInteracted` (ya existía desde el 22/09: es la única que Javier había abierto antes) |
| 01:22:14 | `Administracion\Nominas` | `LastWriteTime` |
| 01:22:49 | `Administracion\Bancos` | `LastWriteTime` |
| 01:26:03 | `Clientes` | `LastWriteTime`; también es la última escritura de la clave `Compartido` |

Después abre `C:\Windows` (01:29:08) y `C:\Windows\Temp` (01:29:10).

- **Cómo se estiman las horas:** la marca `LastWriteTime` es de la **clave**, no de la carpeta. En una carpeta sin subcarpetas abiertas coincide con su apertura. En una carpeta padre refleja la última vez que cambió su lista de hijas.
- **Corroboración:** son estimaciones, y conviene cruzarlas con los LNK de `Recent` del diario del laboratorio 5 (01:14:02, 01:15:11, 01:16:37, 01:20:05, 01:22:14, 01:22:49, 01:26:03 y 01:29:10), que coinciden.
- **`Electoral_08N`:** no hay ninguna ShellBag de esta subcarpeta ni de otra dentro de `Planificacion`.

**3. Rutas escritas y búsquedas.**
- **TypedPaths:** `url1` = `D:\Compartido\Ediciones\Atalaya_Especial_Elecciones`, la más reciente, con LastWrite 01:16:36. Es decir, el atacante **escribió la ruta completa a mano**, un segundo antes de que se registre la ShellBag. `url2` (`\\BKP01\Logs`) y `url3` (`C:\Scripts`) son de Javier, de octubre.
- **WordWheelQuery:** `MRUListEx` = 1, 0, así que el más reciente es **«contraseñas»** (01:24:16, LastWrite de la clave) y el anterior es **«atalaya»**.
- **Hora de «atalaya»:** no puede salir de WordWheelQuery, que solo fecha el último término. Sale de la ShellBag de tipo *Search Folder* «atalaya», con ámbito `Ediciones`, a las **01:18:04**. La de «contraseñas» tiene ámbito `Administracion` y es de las 01:24:17.

**4. Ejecutar.** RunMRU: `MRUList` = `ab`. El más reciente, `a`, es **`cmd`** (LastWrite 01:29:12). `b` es `fsmgmt.msc`, de Javier.

**5. UserAssist.**
- **Los del 03/11:**
  - `Microsoft.Windows.Explorer` y el acceso directo de la barra de tareas «Explorador de archivos», a las 01:13:58, cuando abre el Explorador tras entrar.
  - **`{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\cmd.exe`**, 2 ejecuciones, la última a las **01:29:12**.
- **El resto es de Javier** (ServerManager, mmc, notepad, Panel de control, 22/09-14/10).
- **Descodificación a mano:** el valor `{1NP14R77-02R7-4R5Q-O744-2RO1NR5198O7}\pzq.rkr` se descodifica con ROT13 (A↔N, C↔P, E↔R, D↔Q, B↔O; `pzq.rkr` → `cmd.exe`; los números no cambian). El GUID es la carpeta conocida System32.

**6. Por qué no aparece PsExec en UserAssist.** UserAssist solo registra lo que se lanza desde la interfaz gráfica (Explorador, Inicio, Ejecutar). PsExec se lanzó **desde la consola `cmd`** abierta a las 01:29. Es la firma que describe el capítulo: Explorador, luego Ejecutar → cmd, y a partir de ahí silencio en la colmena.

Sí hay rastro indirecto en la misma colmena: `Software\Sysinternals\PsExec\EulaAccepted` = 1, con LastWrite **01:44:10**. Es la escritura de `NTUSER.DAT` que se ve en el diario del laboratorio 5. Es una prueba de que se aceptó la licencia con esta cuenta, no de cuántas veces se ejecutó (laboratorio 19).

**7. Objetivos del atacante.**
- **Lo que muestran los artefactos:**
  - Una ruta **escrita de memoria** hacia el especial de Atalaya: lo conocía antes de entrar.
  - Una búsqueda de «atalaya».
  - Visitas a nóminas y bancos.
  - Una búsqueda de «contraseñas» en Administracion, que apunta a credenciales.
  - Clientes, y por último `C:\Windows\Temp`, donde dejará PsExec a las 01:43.
  - Encaja con la exfiltración de Ediciones y Administracion (laboratorio 12).
- **Las papeletas:** **no se puede afirmar** que buscara las rutas de las papeletas.
  - Abrió `Planificacion` durante algo más de un minuto (hasta la siguiente carpeta a las 01:21:58), pero **no hay ShellBag de `Electoral_08N` ni de ninguna subcarpeta**, ni ninguna búsqueda o ruta escrita relacionada.
  - El hecho es «abrió la carpeta raíz de Planificacion». La intención queda como pregunta abierta, como dice Clara.

**Para profundizar (respuesta esperada).** Sí: la carpeta del pendrive aparece en las ShellBags aunque el pendrive ya no esté. El shell item conserva sus marcas de creación, modificación y acceso (formato DOS, 2 s de resolución), y la clave tiene su `LastWriteTime`. Si el pendrive es FAT32/exFAT, no hay referencia MFT.

# Solucionario · Laboratorio 5 (no incluir en lab-05.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK y los hashes coinciden con MANIFIESTO.txt.

**1. Creación de `tr.exe`.**
- **Ruta y referencia:** `C:\Windows\Temp\tr.exe` (entrada MFT 94477, secuencia 2) en el diario de C: de FS01.
- **Creación:** el primer registro, `FileCreate`, es del **04/11/2026 a las 02:31:07.0436 UTC** (03:31 hora de Valencia).
- **Motivos que siguen en el mismo segundo:** `DataExtend|FileCreate`, `DataOverwrite|DataExtend|FileCreate` y `DataOverwrite|DataExtend|FileCreate|Close` (02:31:07.2207). Se crea el fichero, se escribe su contenido y se cierra.
- **Contexto:** 61 segundos antes, a las 02:30:06, se modifica `StartupProfileData-NonInteractive` de `adm-jsoler`. Es la sesión remota de PowerShell que llega desde DC01 (capítulo 19).

**2. Inicio y fin del cifrado en D:.**
- **Primer renombrado a `.tinta`:** 02:31:40.1182066 (`Compartido\Administracion\Bancos\Bancos_1159_234.pdf`).
- **Último:** 02:57:58.7731905 (`Compartido\Planificacion\Rutas\2026-11-06\Ruta_Sur_57.xlsx`).
- **Patrón por fichero:**
  - `RenameOldName` y `RenameNewName` en la misma marca;
  - `RenameNewName|Close`;
  - `DataOverwrite`;
  - `DataOverwrite|DataExtend` y `DataOverwrite|DataExtend|Close`. El `DataExtend` final indica que se añade algo al final, probablemente un pie con la clave o los metadatos del cifrado.

**3. Ficheros cifrados: 3.214.**
- **Cómo contarlos:** filtra `UpdateReasons` = `RenameNewName` (exacto) y `Extension` = `.tinta`. Hay 3.214 registros, uno por fichero.
- **Qué no contar:** todos los registros con `.tinta`, porque cada fichero tiene cinco.
- **Comprobación:** hay 3.214 combinaciones únicas de `EntryNumber`-`SequenceNumber` con `.tinta`.
- **Notas de rescate:** 55 ficheros `LEEME_TINTAROJA.txt` (`FileCreate`), uno en cada carpeta con ficheros cifrados. No se renombran y no deben contarse.

**4. Carpetas más afectadas.**

| Carpeta | Ficheros | Franja (UTC) |
| --- | --- | --- |
| Ediciones | 1.236 | 02:38:11 – 02:48:17 |
| Planificacion | 1.182 | 02:48:18 – 02:57:58 |
| Administracion | 498 | 02:31:40 – 02:35:44 |
| Clientes | 298 | 02:35:44 – 02:38:10 |

El orden es alfabético por ruta. **Sí, las rutas de las papeletas están afectadas:** `Planificacion\Electoral_08N` y sus subcarpetas tienen 590 ficheros cifrados entre las 02:49:22 y las 02:54:12:
- `Rutas_Madrid`, `Rutas_Toledo`, `Rutas_Guadalajara`, `Rutas_Cuenca`, `Rutas_CiudadReal`, `Rutas_Avila` y `Rutas_Segovia`, unos 65 ficheros cada una;
- `Albaranes_firmados`;
- la raíz de `Electoral_08N`.

También se cifraron las rutas diarias (`Planificacion\Rutas\2026-11-02` a `2026-11-06`, entre ellas `Rutas_Jueves.xlsx`) y las hojas de carga. Por eso a las 04:15 el sistema de rutas no generó nada.

Las subcarpetas de Ediciones con más ficheros son `Atalaya_Especial_Elecciones` (353) y `Revistas` (352).

**5. Borrado de `tr.exe`.** `FileDelete|Close` el 04/11 a las **02:58:44.6127**. Vivió 27 min 37 s. Lo confirma el `$LogFile`: `DeallocateFileRecordSegment` de la referencia 94477 con un registro USN embebido `FILE_DELETE+CLOSE`.

**6. Qué aporta el `$LogFile`.**
- **Operaciones de bajo nivel** que el diario no tiene: la liberación del registro MFT (`DeallocateFileRecordSegment`), la baja en el índice `$I30` de `Windows\Temp` y los cambios de tamaño y de *mapping pairs* de `$DATA`. Es una fuente **independiente** que corrobora el borrado.
- **Actividad en los últimos minutos:**
  - `~df71a2.tmp` en `Windows\Temp`: se crea a las 02:58:50, se le asignan 5 clústeres (18.432 bytes) a las 02:58:51 y se libera su registro a las 02:59:05.
  - `Security.evtx` (02:59:12.44) y `System.evtx` (02:59:12.70): `SetNewAttributeSizes` de 20.975.616 a 69.632 bytes, liberación de clústeres y reescritura de la cabecera ElfFile. Es la huella de un **vaciado de registros** (capítulo 20). El diario de C: muestra lo mismo como `DataTruncation`.
- **Nota:** el `$LogFile` solo cubre desde las 02:50 aproximadamente. No sirve para nada anterior.

**7. `BasicInfoChange` en PC-CONTA03.**
- **Registros:** `msedgeupdate.exe` (entrada 214533-3) tiene `FileCreate` a las 09:05:48.1203347, `DataExtend|FileCreate|Close` a las 09:05:48.99 y **`BasicInfoChange` a las 09:05:49.3318821** (con `Close` a las 09:05:49.3320).
- **Relación con el laboratorio 4:**
  - Es la misma marca que `LastRecordChange0x10` de su entrada en la `$MFT`.
  - Prueba con una fuente independiente que las marcas se manipularon 1,2 s después de crear el fichero.
  - El diario no se ve afectado por el timestomping.
- **Otros registros del extracto que cuentan la historia:**
  - descarga como `Unconfirmed 512339.crdownload`, renombrado a `FRA-2026-1187.zip` a las 09:03:52 y flujo `Zone.Identifier` (`NamedDataExtend|StreamChange`);
  - `Recent\FRA-2026-1187.zip.lnk` (09:04:07);
  - `Temp1_...\FRA-2026-1187.pdf.lnk` (09:05:18), **sin** flujo `Zone.Identifier` (ningún `StreamChange`; capítulo 16);
  - dos parejas de `__PSScriptPolicyTest` creadas y borradas (09:05:21 y 09:05:48);
  - la carpeta `EdgeUpdate` (09:05:47.98);
  - `NTUSER.DAT` escrito a las 09:06:07, que encaja con la clave `Run` de las 09:06:02;
  - el Prefetch del implante (09:06:08).

**Para profundizar.** 3.214 ficheros en 26 min 18,7 s son unos 122 ficheros por minuto, unos 2 por segundo. Las maquetas de `Ediciones` (`.indd`, `.tif`, `.pdf`) suelen pesar decenas de megabytes, así que ese ritmo encaja mejor con un **cifrado parcial** (solo los primeros bytes o bloques alternos) que con uno completo. Para confirmarlo harían falta:
- los tamaños de los ficheros (`$MFT`);
- el análisis de un fichero `.tinta` frente a su original de la copia de seguridad, para ver qué bloques cambian;
- el análisis estático de `tr.exe`, del que no hay copia porque se autoborró (salvo en clientes: el laboratorio 6 tiene PC-CONTA03);
- la lectura de disco del proceso en SRUM (laboratorio 12).

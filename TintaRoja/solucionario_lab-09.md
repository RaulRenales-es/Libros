# Solucionario · Laboratorio 9 (no incluir en lab-09.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK. Los volcados tienen 39 filas de RECmd, 14 eventos 1006 y 15 LNK.

**1. Dispositivos de almacenamiento USB (USBSTOR y USB).**

| Dispositivo | VID / PID | Número de serie | ¿Único? |
| --- | --- | --- | --- |
| Generic Flash Disk (rev. 8.07) | 058F / 6387 | `7&2a1b3c4d&0` | **No.** El segundo carácter es `&`, así que es un número generado por Windows, válido solo en este equipo |
| SanDisk Cruzer Blade (rev. 1.00) | 0781 / 5567 | `4C530001230517109283` | Sí |
| **Kingston DataTraveler 3.0** (rev. PMAP) | **0951 / 1666** | **`60A44C3FAE22F1B0A9B31C27`** | Sí |
| SanDisk Extreme Pro (rev. 0) | 0781 / 5580 | `03034520120922172340` | Sí |

El SanDisk Extreme Pro, de etiqueta `IR-TOOLS`, es **el pendrive del CSIRT**: se conectó el 04/11 a las 15:14:30 para el triaje de KAPE (registro de actuaciones del laboratorio 1). Es el mismo número de serie que aparece en PC-CONTA03 (laboratorio 7). No tiene `0067` porque el registro se copió con el pendrive todavía conectado. Hay que identificarlo y descartarlo.

**2. Cronología del Kingston (UTC).**
- **Primera conexión:** 03/11/2026 **16:22:07.32**. Fuente: `USBSTOR\...\Properties\{83da6326…}\0064` (y 0065, instalación del controlador, a las 16:22:08).
- **Última conexión:** **16:46:02**. Fuente: propiedad `0066`; el 1006 correspondiente es de las 16:46:04.
- **Última retirada:** **16:49:30**. Fuente: propiedad `0067` y el evento 1006 de retirada (`Capacity: 0`) a la misma hora.

**3. setupapi.dev.log.**
- **Sección:** `[Device Install (Hardware initiated) - USBSTOR\Disk&Ven_Kingston&Prod_DataTraveler_3.0&Rev_PMAP\60A44C3FAE22F1B0A9B31C27&0]`.
- **Horas:** `Section start 2026/11/03 17:22:07.318` y `Section end 17:22:09.512`. Son **hora local** (Romance Standard Time, CET, UTC+1 en noviembre), es decir, **16:22:07.318 UTC**, idéntica a `0064`.
- **Trampa:** quien no convierta dirá que se conectó una hora más tarde.
- **Volumen:** la sección siguiente (`WPDBUSENUM`, 17:22:09.958 local) es la instalación del volumen, con `DevDesc` = `MARCOS_32G`.

**4. Letra y etiqueta.**
- **Etiqueta: `MARCOS_32G`.** La dan `Windows Portable Devices\...\FriendlyName`, `setupapi` y el VBR del 1006: los bytes 0x47-0x51 son `MARCOS_32G `.
- **Letra: E:.** La dan los LNK (`E:\Clientes\...`, `E:\Tarifas_2027.pdf`).
- **Trampa:** `MountedDevices\DosDevices\E:` apunta **hoy** al SanDisk Extreme Pro del CSIRT, el último que recibió esa letra. La letra se reutiliza, por eso hay que ir por el GUID.
- **GUID de volumen:** `\??\Volume{7c3e1f20-9a4b-11f1-b5d2-00155d2a6e41}`, cuyo dato contiene el número de serie del Kingston.

**5. Usuario.** **mvidal.** El GUID `{7c3e1f20-9a4b-11f1-b5d2-00155d2a6e41}` está en `MountPoints2` de **su** `NTUSER.DAT`, con LastWrite 03/11 16:46:05, el segundo montaje. Los LNK que apuntan al pendrive están en su carpeta `Recent`.

Por contraste, el GUID del pendrive del CSIRT (`{c81d2e44…}`) **no** está en el `MountPoints2` de mvidal. Se montó con la sesión de `adm-cibanez`.

**6. Número de conexiones.** **Dos**, según los eventos 1006: 16:22:09 a 16:44:51, y 16:46:04 a 16:49:30. USBSTOR solo guarda la primera (0064) y la última (0066 y 0067), así que no permite saber que hubo una desconexión intermedia.

En total, el Cruzer tiene tres conexiones en el registro de eventos (12/06, 03/07 y 30/09). El Generic no tiene ninguna porque el registro empieza el 04/05 y su conexión fue en febrero. Los eventos del lector de tarjetas interno (`Generic- SD/MMC`, capacidad 0) son ruido.

**7. Ficheros abiertos desde el pendrive.**
- `Clientes.lnk` → `E:\Clientes` (16:30:44)
- `Clientes_2026.xlsx.lnk` → `E:\Clientes\Clientes_2026.xlsx` (**16:31:05**)
- `Tarifas_2027.pdf.lnk` → `E:\Tarifas_2027.pdf` (**16:38:17**)

**Cómo se demuestra que estaban en el Kingston:**
- Los tres LNK dicen `DriveType` = Removable, `VolumeLabel` = MARCOS_32G y `VolumeSerialNumber` = **5A1E2C9B**.
- En el VBR del evento 1006 (`Vbr0`), el número de serie del volumen FAT32 está en el desplazamiento **0x43**: `9B 2C 1E 5A` en little endian, es decir, **0x5A1E2C9B**.
- **Coinciden.**

`Presentacion_cliente_2026.pptx.lnk` también apunta a una unidad E:, pero su número de serie es `2E4F8A11` y su etiqueta, `SANDISK`. Era el Cruzer, el 30/09. **Misma letra, otro dispositivo.**

**Indicios de copia (inferencia):**
- **Creación posterior a la modificación:** en los LNK del pendrive, la creación del destino (16:27:40 y 16:28:02, dentro de la primera conexión) es **posterior** a su modificación (29/10 y 30/10). Es la firma de una copia hecha el 03/11 entre las 16:27 y las 16:28.
- **Origen probable:**
  - `Tarifas_2027.pdf (2).lnk` muestra que el mismo PDF (1.093.270 bytes, modificado el 30/10 12:40:54) se abrió desde `\\FS01\Compartido\Clientes\Tarifas` a las 16:12.
  - `Clientes_2026 (2).xlsx.lnk` muestra que el Excel (2.214.710 bytes) se abrió desde `Documents\Comercial` a las 16:13.
- **Límite:** un LNK demuestra que se abrió, no que se copiara.

**8. Valoración (modelo).**
- **Hechos:** el 03/11, entre las 16:22 y las 16:49 UTC (horario laboral), la sesión de mvidal montó dos veces un Kingston DataTraveler (`60A44C3FAE22F1B0A9B31C27`, `MARCOS_32G`). Desde él se abrieron `Clientes_2026.xlsx` y `Tarifas_2027.pdf`, cuyas copias en el pendrive se crearon a las 16:27-16:28.
- **Hechos:** ningún artefacto relaciona la cuenta mvidal ni PC-COMER02 con la intrusión. El atacante usó lferrer, adm-jsoler y soporte.ti, de madrugada y en remoto, y exfiltró por red desde PC-CONTA03.
- **Inferencia:** es una probable sustracción de información comercial por un empleado saliente, **no relacionada** con Tinta Roja.
- **Qué hacer:** se documenta como hallazgo colateral y se traslada a la dirección jurídica.

**Para profundizar.** En el `Vbr0` del Kingston:
- los bytes 0x52-0x59 dicen `FAT32   ` y 0x43-0x46 contienen `9B2C1E5A`, que es el número de serie 5A1E-2C9B, el mismo que el de los LNK;
- `hidden sectors` = 2048 (0x1C) coincide con el inicio de la partición en el MBR (entrada en 0x1BE, tipo 0x0C, LBA 2048).

En los volúmenes exFAT (Cruzer y CSIRT), el número de serie está en el desplazamiento 0x64.

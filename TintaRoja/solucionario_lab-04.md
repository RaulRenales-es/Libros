# Solucionario · Laboratorio 4 (no incluir en lab-04.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK y los hashes coinciden con MANIFIESTO.txt. El CSV tiene 6.128 filas.

**Trampa de partida.** MFTECmd solo rellena las columnas 0x30 cuando alguna marca de $FILE_NAME difiere de $STANDARD_INFORMATION.
- Si filtras por `Created0x10` entre el 1 y el 5 de noviembre, **el implante no aparece**, porque su SI dice 2023.
- Si filtras solo por `Created0x30`, pierdes los ficheros cuyas dos series coinciden.
- Lo correcto es filtrar por las dos (o una columna calculada que use `Created0x30` y, si está vacía, `Created0x10`) y anotar el criterio en el cuaderno.

**1. Ejecutables creados en ProgramData y perfiles del 1 al 5 de noviembre.**

| Entrada | Ruta | Creado (FN) | Valoración |
| --- | --- | --- | --- |
| 214533 | `.\ProgramData\EdgeUpdate\msedgeupdate.exe` | 02/11 09:05:48.1203347 | **Sospechoso** (ver abajo) |
| 214622 | `.\Users\Public\Music\nc64.exe` (InUse = False, borrado) | 02/11 10:22:04 | Sospechoso: netcat en una carpeta de música (cap. 11) |
| 214946 | `.\Users\Public\Music\rcl.exe` | 03/11 01:58:12 | Sospechoso: nombre corto en Public\Music (rclone, cap. 10) |
| 215362-215374 | `.\ProgramData\Microsoft\Windows Defender\Platform\4.18.25090.3009-0\*.exe` | 03/11 14:12:05 | Legítimos: actualización de la plataforma de Defender |

Por qué `msedgeupdate.exe` es sospechoso:
- **Ruta.** El actualizador legítimo de Edge está en `Program Files (x86)\Microsoft\EdgeUpdate`, y sus registros, en `ProgramData\Microsoft\EdgeUpdate\Log`. No existe una carpeta `ProgramData\EdgeUpdate`.
- **Carpeta nueva.** La carpeta se creó 0,14 s antes que el fichero.
- **Fechas contradictorias.** SI dice 2023 y FN, noviembre de 2026.

Los ejecutables de Defender son un buen distractor:
- Están en ProgramData y se crearon en la ventana.
- Tienen `Copied = True`, porque su fecha de modificación (26/09) es anterior a la de creación. Es lo normal en un instalador, que conserva la fecha del paquete.
- Su SI y su FN de creación coinciden, con decimales normales.

**2. Entrada y secuencia.** Entrada 214533 (0x34605), secuencia 3 (clave `0x00034605-0x00000003`). Su directorio padre es la entrada 214532-2, `ProgramData\EdgeUpdate`.

**3. Indicios de timestomping** (hay al menos cinco):
1. **SI<FN = True.** La creación en SI (2023-06-14) es anterior a la creación en FN (2026-11-02), lo que no ocurre en un fichero normal.
2. **uSecZeros = True.** Las tres marcas SI manipuladas (creación, modificación y acceso) tienen .0000000.
3. **Tres marcas SI idénticas al segundo redondo**, algo que un fichero real casi nunca presenta.
4. **La marca SI LastRecordChange no se manipuló**: 2026-11-02 09:05:49.3318821, 1,2 s después de la creación FN. Marca la hora del cambio de fechas (coincide con el `BasicInfoChange` del diario de cambios, lab 5).
5. **Número de entrada incoherente.** Las entradas 214522-214540 son ficheros del 02/11 entre las 09:03 y las 09:08. Un fichero de junio de 2023 no puede tener una entrada asignada en noviembre de 2026.
6. **La carpeta padre se creó el 02/11 a las 09:05:47.** Un fichero no puede ser anterior a su carpeta, salvo que se haya movido allí, y en ese caso FN reflejaría el movimiento.

**4. Comprobación en hexadecimal.** El registro empieza por `FILE`. El primer atributo está en 0x38: tipo `10 00 00 00` (SI), longitud 0x60, contenido de 0x48 bytes en el desplazamiento 0x18 del atributo. El contenido empieza, por tanto, en 0x38 + 0x18 = **0x50**.
- **SI creación, en 0x50:** `80 4D 70 20 AA 9E D9 01`.
  - En little endian es 0x01D99EAA20704D80 = 133.312.117.510.000.000 intervalos de 100 ns desde el 01/01/1601.
  - Equivale a 13.331.211.751 s; si se restan 11.644.473.600 s (de 1601 a 1970), quedan 1.686.738.151 s de época Unix, es decir, **2023-06-14 10:22:31 UTC**, con resto 0.
  - Ese resto 0 es la parte fraccionaria a cero.
- **SI cambio de registro, en 0x60:** `A5 38 9E 5A A9 6A DD 01`, que es 0x01DD6AA95A9E38A5, es decir, 2026-11-02 09:05:49.3318821.
- **FN:**
  - El primer $FILE_NAME (0x98, longitud 0x78) es el nombre DOS `MSEDGE~1.EXE` (espacio de nombres 2).
  - El segundo (0x110, longitud 0x80) es `msedgeupdate.exe` (espacio 1, Win32).
  - En cada uno, el contenido empieza 0x18 más allá. Los 8 primeros bytes son la referencia al padre: `04 46 03 00 00 00 02 00`, es decir, la entrada 0x34604 = 214532 con secuencia 2. La creación está a continuación: en 0xB8 y en 0x130, `93 5A E5 59 A9 6A DD 01`, que es 0x01DD6AA959E55A93, es decir, **2026-11-02 09:05:48.1203347**.
- **Detalle:** en el FN los tamaños están a 0. Es normal, porque Windows no actualiza el tamaño del $FILE_NAME al escribir el contenido.
- **$DATA (0x190):** no residente, 0x65 = 101 clústeres a partir del LCN 0x2F41A8, tamaño real 0x64C00 = 412.672 bytes.
- **Valores de corrección:** los bytes 0x1FE y 0x3FE contienen `0F 00`, el valor de secuencia de actualización (en 0x30). Los bytes originales (`00 00`) están en 0x32 y 0x34.

**5. Origen de las fechas falsas.** Tres entradas tienen exactamente `2023-06-14 10:22:31.0000000` en `LastModified0x10`:
- `.\Program Files (x86)\Microsoft\EdgeUpdate\MicrosoftEdgeUpdate.exe` (212521)
- `...\EdgeUpdate\1.3.187.41\MicrosoftEdgeUpdate.exe` (212523)
- `...\1.3.187.41\MicrosoftEdgeUpdateCore.exe` (212524)

Son los ficheros del actualizador legítimo, reinstalados el 28/10. Su fecha de modificación es la del paquete, con segundos redondos porque proceden de un archivo comprimido.

Lo más probable es que el atacante copiara la fecha de `MicrosoftEdgeUpdate.exe`, el fichero al que imita por su nombre, y la aplicara a las tres marcas SI. Además, la versión 1.3.187 es la que aparece en el User-Agent del implante. Es una inferencia: el capítulo 14 confirma que `s.ps1` fijaba la fecha del 14 de junio de 2023.

Este hallazgo también enseña algo: los ficheros legítimos tienen `uSecZeros = True` sin estar manipulados. Por eso un solo indicio no basta.

**6. Creación real.** 2026-11-02 09:05:48.1203347 UTC. En Valencia, el 2 de noviembre ya rige el horario de invierno (CET, UTC+1), así que son las **10:05:48 hora local del lunes 2 de noviembre**.

**7. Contexto, un minuto antes y un minuto después** (horas UTC del 02/11):
- **09:03:51-09:03:52, entrada 214523:** la descarga de `FRA-2026-1187.zip`, hoy `$R7K2Q9M.zip` en la papelera de lferrer. Tiene un flujo `Zone.Identifier` con `HostUrl=https://atalaya-docs.example/liq/FRA-2026-1187.zip` (capítulo 16). El fichero `$I7K2Q9M.zip` es su registro de papelera, del borrado de las 09:12:30.
- **09:05:18, entradas 214527-214528:** `Temp\Temp1_FRA-2026-1187.zip\FRA-2026-1187.pdf.lnk`.
  - Es el acceso directo extraído del ZIP.
  - `Copied = True` y `uSecZeros = True` en su fecha de modificación, 27/10 16:48:02. Es la fecha guardada en el ZIP, con precisión de dos segundos, y coincide con la creación del LNK en la máquina del atacante (capítulo 15).
  - Tiene `Zone.Identifier` heredado del ZIP.
- **09:05:21 y 09:05:48, entradas 214529-214530 y 214534-214535:** cuatro ficheros `__PSScriptPolicyTest_*.ps1/.psm1` borrados (InUse = False). Los crea PowerShell al arrancar para comprobar la política de ejecución. Prueban **dos arranques de PowerShell** en la sesión de lferrer, coherentes con los dos dobles clics del capítulo 15.
- **09:05:22:** se modifica `StartupProfileData-NonInteractive`, otra huella de PowerShell no interactivo.
- **09:05:47.98, entrada 214532:** se crea la carpeta `ProgramData\EdgeUpdate`.
- **09:06:08, entrada 214536:** `Windows\Prefetch\MSEDGEUPDATE.EXE-7C2E91B4.pf`. El implante se ejecutó unos diez segundos antes (capítulo 10).
- **El resto (caché de Edge) es ruido de navegación.**

Hilo que conviene anotar para los capítulos siguientes:
- en Public: `l.dmp` (10:15:33, borrado), `Music\nc64.exe` (10:22:04, borrado) y `Music\rcl.exe` y `rclone.conf` (03/11 01:58);
- `Windows\Temp\tr.exe` (04/11 02:33:12);
- los documentos de lferrer renombrados a `.tinta` entre las 02:33:41 y las 02:39:18 del 04/11, con su `LEEME_TINTAROJA.txt` en cada carpeta.

**Para profundizar (respuesta esperada).** Al mover el fichero a otra carpeta, Windows copia los valores de SI en FN. Las marcas FN pasan a mostrar 2023-06-14 10:22:31 y desaparecen los indicios `SI<FN`, aunque `uSecZeros` sigue en ambas series. Solo quedan el número de entrada, la marca `LastRecordChange` y los artefactos externos (diario de cambios, Prefetch, Amcache, eventos).

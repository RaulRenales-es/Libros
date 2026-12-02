# Solucionario · Laboratorio 16 (no incluir en lab-16.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK. Hay 26 URL, 320 visitas (del 26/10 a las 07:35 al 04/11 a las 09:11), una descarga y una cadena de URL.

**1. El fichero -wal.**
- **Sí lo había:** `History-wal`, de **4.210.672 bytes**, modificado el **04/11 a las 09:11:58**. `History` se había escrito por última vez el **03/11 a las 14:52:07**. También había un `History-shm` de 32 KB.
- **Por qué:** Edge seguía abierto cuando se apagó el equipo a las 11:56, así que las últimas transacciones estaban en el -wal y no se habían trasladado (*checkpoint*) a la base de datos principal. El `wal_checkpoint` integró **1.022 páginas** y la base de datos pasó de 5.373.952 a 6.565.888 bytes.
- **Qué se habría perdido:** sin el -wal, la exportación no tendría las **12 visitas** posteriores al 03/11 14:52. Entre ellas están todas las del 04/11: la ERP caída (503), las búsquedas «archivos .tinta no se abren» y «LEEME_TINTAROJA» y la incidencia abierta en la intranet a las 08:09. Además, abrir `History` sin el -wal en un cliente SQLite puede descartarlo o consolidarlo **sobre la evidencia**. Por eso se trabaja con una copia de los tres ficheros.

**2. La visita.** Fila 18644 de `visits` (URL 2210 de `urls`):
- **URL:** `https://atalaya-docs.example/liq/FRA-2026-1187.zip`. Es la **única** URL del dominio, con `visit_count` = 1, `typed_count` = 0 y sin título: es un fichero, no una página.
- **Hora:** `visit_time` = 13438083821402117 → **02/11/2026 09:03:41.40 UTC** (10:03:41 en Valencia).
- **Transición:** `transition` = **939524096** = **0x38000000**:
  - **Bits bajos (`& 0xFF`) = 0, LINK:** se llegó por un enlace.
  - **0x08000000, FROM_API:** la navegación la pidió **otra aplicación** a través del sistema, no la propia Edge. Encaja con un clic en Outlook.
  - **0x10000000 + 0x20000000, CHAIN_START + CHAIN_END:** es el principio y el final de su cadena, así que no hubo redirecciones.
- **Lo que no tiene:** `from_visit` = 0, porque no hubo página previa en Edge, y `segment_id` = 0.

**3. La descarga** (fila 1 de `downloads`):

| Campo | Valor |
| --- | --- |
| `target_path` / `current_path` | `C:\Users\lferrer\Downloads\FRA-2026-1187.zip` |
| `received_bytes` / `total_bytes` | 2.418 / 2.418 |
| `start_time` | 13438083831870211 → **09:03:51.87** |
| `end_time` | 13438083832201190 → **09:03:52.20** |
| `state` | 1 (completa) |
| `danger_type` | **0** (NOT_DANGEROUS): Edge no vio nada peligroso en un ZIP |
| `referrer` | `https://atalaya-docs.example/liq/` |
| `tab_url` | la propia URL del ZIP |
| `mime_type` | `application/zip` |
| `opened` / `last_access_time` | **1** / 09:04:07.41: Lucía lo abrió desde Edge |
| `last_modified` (cabecera del servidor) | `Tue, 27 Oct 2026 18:52:10 GMT`, once minutos después de fabricar el LNK |

- **Cadena de URL:** `downloads_url_chains` tiene **una sola fila** (índice 0) con la misma URL. **No hubo redirecciones:** el fichero llegó del mismo dominio que se pulsó.
- **Diez segundos:** entre la visita (09:03:41) y el inicio de la descarga (09:03:51.87). Fin de la descarga a las 09:03:52.20, como la `$MFT` del ZIP (creación 09:03:51.88, modificación 09:03:52.20).
- **Apertura:** a las 09:04:07.41 Lucía pulsa **Abrir** en la descarga. 140 milisegundos después Windows crea `Recent\FRA-2026-1187.zip.lnk` (09:04:07.55, laboratorio 15).

**4. Conversión a mano de `visit_time`.**

```
13438083821402117 µs / 1.000.000            = 13438083821,402117 s desde 1601-01-01
13438083821,402117 - 11644473600            = 1793610221,402117 s desde 1970-01-01 (Unix)
1793610221 / 86400                          = 20759 días + 32621 s
20759 días desde 1970-01-01                 = 2026-11-02
32621 s = 9 h (32400) + 3 min (180) + 41 s  → 09:03:41
Resultado                                   = 2026-11-02 09:03:41.402117 UTC
```

Comprobación en PowerShell: `[DateTime]::FromFileTimeUtc(13438083821402117 * 10)`. El `* 10` pasa de microsegundos a unidades de 100 ns (FILETIME).

**5. Zone.Identifier.**
- **El ZIP** (`$R7K2Q9M.zip`, 133 bytes de flujo):
  - **`ZoneId=3`**, zona de **Internet**;
  - `ReferrerUrl=https://atalaya-docs.example/liq/`;
  - **`HostUrl=https://atalaya-docs.example/liq/FRA-2026-1187.zip`**.

  Coinciden con `referrer` y con la URL de la tabla `downloads`: Edge escribe en la marca los datos de su propia descarga. El flujo **sobrevivió** al traslado a la papelera.
- **El LNK extraído** (`Temp1_FRA-2026-1187.zip\FRA-2026-1187.pdf.lnk`) **no tiene** `Zone.Identifier`: solo `:$DATA`. Lo confirman la `$MFT` (`HasAds = False`, laboratorio 15) y el diario, que no tiene ningún `StreamChange` (laboratorio 5).
- **Qué implica:**
  - el fichero que realmente se ejecutó no llevaba marca de Internet, y por eso no hubo aviso de seguridad al abrirlo;
  - **que un fichero no tenga marca no prueba que no viniera de Internet**: la procedencia se demuestra por la cadena ZIP descargado → extracción en `Temp1_` → ejecución;
  - el motivo exacto (un ZIP manipulado para no propagar la marca o un fallo de propagación) no se puede determinar con estos volcados; haría falta analizar el ZIP en un entorno aislado.
- **Contraste:** las facturas de Downloads, guardadas desde Outlook, tienen `ZoneId=3` **sin** `HostUrl`. Esa es la marca que pone Outlook a sus adjuntos; la del ZIP es la de un navegador.

**6. Otros dominios.**
- **El mismo dominio:** ninguna otra visita a `atalaya-docs.example`, ni antes ni después.
- **Dominios parecidos:** **`www.edicionesatalaya.example`**, la web **legítima** de Grupo Editorial Atalaya: 5 visitas entre el 27/10 y el 29/10 (portada y novedades), escritas a mano o desde un enlace normal.
- **Qué demuestra:** Lucía conocía la web real, que no lleva guion. El atacante registró **`atalaya-docs.example`** para alojar el fichero y, como se verá en el laboratorio 17, **`ediciones-atalaya.example`** para enviar el correo. Los dos **suenan** a la editorial y no son suyos.
- **Después del 02/11:** ningún dominio externo sospechoso. El 04/11 solo aparecen la intranet, la ERP caída, dos búsquedas sobre la nota de rescate y la incidencia.

**7. Línea temporal integrada (02/11, UTC).**

| Hora | Fuente (laboratorio) | Hecho |
| --- | --- | --- |
| 08:52:09-08:52:13 | Edge (16), Recent y Excel (15) | Trabajo normal: ERP de devoluciones y `Liquidaciones_Octubre_2026.xlsx` |
| 09:03:41.40 | Edge `visits` (16) | Clic en el enlace del correo desde Outlook (LINK + FROM_API) |
| 09:03:51.87-09:03:52.20 | Edge `downloads` (16), `$MFT` (4), diario (5) | Descarga de `FRA-2026-1187.zip`, 2.418 bytes, `ZoneId=3` |
| 09:04:07.41-09:04:07.55 | Edge `downloads.opened` (16), Recent y Jump List del Explorador (15) | Lucía abre el ZIP |
| 09:05:18.66 | `$MFT` (4, 15) | Extracción a `Temp1_FRA-2026-1187.zip\FRA-2026-1187.pdf.lnk`, sin marca de Internet |
| **09:05:20.41** | 4688 (14) | **Primer `powershell.exe -w hidden -ep bypass -enc …`, padre `explorer.exe`** |
| 09:05:21.01 / 09:05:21.44 | PowerShell 400 / 4104 (14) | La cuna de descarga de `http://198.51.100.23/s.ps1` |

Treinta y nueve segundos desde el clic hasta la ejecución de PowerShell. El correo que contenía el enlace es el objeto del laboratorio 17.

**Para profundizar (respuesta esperada).**
- **Sin el -wal:** los cambios más recientes (las últimas visitas y, a menudo, la propia descarga) no aparecen.
- **Con el -wal en la misma carpeta:** DB Browser y Hindsight lo leen y lo integran en la copia. Por eso la copia nunca debe ser la evidencia.
- **Hindsight:** muestra la transición descodificada (por ejemplo, `link; from_api; chain_start; chain_end`) y las horas ya convertidas.

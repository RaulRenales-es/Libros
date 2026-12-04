# Solución del laboratorio 4: adquirir y comprobar la completitud

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. El primer intento

```python
import pandas as pd
p = pd.read_csv('L04_EV05_UAL_primer_intento.csv')
p['dia'] = p.CreationDate.str[:10]
p.groupby('dia').size()
p[['ResultIndex','ResultCount']].agg(['min','max'])
```

| Día | Registros |
| --- | --- |
| 2027-01-21 | 11210 |
| 2027-01-22 | 13400 |
| 2027-01-23 | 1700 |
| 2027-01-24 | 1500 |
| 2027-01-25 | 13600 |
| 2027-01-26 | 8590 |

Total: **50.000 registros**. La búsqueda pedía del 01/12/2026 al 26/01/2027, pero los registros solo cubren del 21/01 a las 07:26 al 26/01 a las 15:29: unos cinco días de cincuenta y siete. Tres pruebas de que está truncada:

1. `ResultCount` vale exactamente 50.000 en todas las filas y `ResultIndex` llega a 50.000: es el máximo que devuelve una sesión de `Search-UnifiedAuditLog` con `ReturnLargeSet`, no el número real de registros.
2. El periodo cubierto no llega al inicio del periodo pedido.
3. El primer día aparece incompleto (empieza a media tarde), algo imposible en un tenant con actividad continua.

La regla: si una búsqueda devuelve un número redondo igual al límite de la herramienta, está truncada. Hay que dividirla en intervalos más pequeños.

## 2. Duplicados del 07/01

```python
i = pd.read_csv('L04_EV05_UAL_intervalos.csv')
len(i), i.Identity.nunique()
```

**12.446 filas antes** y **12.104 registros únicos después** de eliminar duplicados por `Identity`: 342 duplicados, un **2,7 %**. Hay dos causas: la API devuelve algunos registros repetidos entre páginas, y los límites de intervalo son inclusivos, así que lo que cae en el segundo exacto de cambio de hora aparece en dos intervalos (columna `Intervalo` distinta, mismo `Identity`). Se eliminan por `Identity`, nunca por fecha y operación, porque dos registros legítimos distintos pueden coincidir en ambos.

## 3. Registros por hora

| Hora UTC | Todo el tenant | Solo inavarro |
| --- | --- | --- |
| 00 | 7 | 0 |
| 01 | 20 | 0 |
| 02 | 57 | 0 |
| 03 | 116 | 0 |
| 04 | 237 | 0 |
| 05 | 393 | 0 |
| 06 | 667 | 0 |
| 07 | 973 | 5 |
| 08 | 1428 | 225 |
| 09 | 1426 | 19 |
| 10 | 1566 | 5 |
| 11 | 1531 | 7 |
| 12 | 1263 | 6 |
| 13 | 962 | 6 |
| 14 | 616 | 7 |
| 15 | 451 | 4 |
| 16 | 198 | 1 |
| 17 | 102 | 2 |
| 18 | 53 | 3 |
| 19 | 22 | 4 |
| 20 | 6 | 2 |
| 21 | 3 | 1 |
| 22 | 5 | 5 |
| 23 | 2 | 2 |

La curva del tenant es la de un día laborable: casi nada de noche, subida a partir de las 06:00 UTC (07:00 en Murcia), máximo a media mañana y bajada por la tarde. A esta escala no se ve nada raro. El patrón anómalo aparece al filtrar por `inavarro`: entre las 08:00 y las 08:59 hay 225 registros, frente a una media de 4 en sus otras horas con actividad. Son los 214 `MailItemsAccessed` de tipo `Bind` desde 203.0.113.88 entre las 08:12 y las 08:40, la regla `..` de las 08:47 y, a las 09:05-09:12, los nueve `FileAccessed` de su OneDrive. Lo verás en el capítulo 13.

## 4. Cuenta de almacenamiento frente a Graph

Descomprime, une y cuenta:

```
find insights-logs-signinlogs -name PT1H.json -exec cat {} + > storage_0107.json
wc -l storage_0107.json                                     # 1488
jq -s 'map(.properties.id) | unique | length' storage_0107.json   # 1481
jq 'length' L04_EV01_graph_20270107.json                    # 1481
```

La cuenta de almacenamiento tiene **1.488 líneas** y la exportación de Graph **1.481 registros**. La diferencia son **7 registros duplicados** en los `PT1H.json`: mismo `properties.id`, mismo contenido. El envío de los registros de diagnóstico garantiza la entrega «al menos una vez», así que hay que eliminar duplicados por el identificador. Después de hacerlo, las dos fuentes coinciden registro a registro. Si no coincidieran, las causas habituales son el retraso de ingesta (la exportación de Graph se hizo antes de que llegara todo), un filtro de fechas en otra zona horaria o una categoría no exportada.

## 5. Correspondencia de campos

| Cuenta de almacenamiento | Graph | Comentario |
| --- | --- | --- |
| `time` | `createdDateTime` | En la cuenta, con siete decimales |
| `callerIpAddress` y `properties.ipAddress` | `ipAddress` | |
| `resultType` (texto) | `status.errorCode` (número) | `"50074"` frente a `50074` |
| `resultDescription` | `status.failureReason` | |
| `identity` | `userDisplayName` | |
| `correlationId` y `properties.correlationId` | `correlationId` | |
| `properties.*` | campos de primer nivel | En la cuenta, el registro de Graph va dentro de `properties` |

En Log Analytics y Sentinel, los mismos campos se llaman `TimeGenerated`, `IPAddress`, `ResultType`, `ResultDescription`, `CorrelationId`.

## 6. Manifiesto de EV-05

Ejemplo:

```
ID de evidencia: EV-05
Descripción: Registro unificado de auditoría completo de Citrimed
Origen: Microsoft Purview, tenant 7d3e9a10-..., cuenta faro.ir@citrimed.example (View-Only Audit Logs)
Herramienta y versión: Microsoft-Extractor-Suite 3.0.2 (Get-UAL) sobre ExchangeOnlineManagement 3.6.0
Orden: Get-UAL -StartDate 2026-12-01T00:00Z -EndDate 2027-01-26T18:00Z -Interval 60 -Output CSV
Periodo solicitado: 01/12/2026 00:00 – 26/01/2027 18:00 UTC. Periodo cubierto: el mismo (comprobado por día y por hora)
Filtros: ninguno
Registros: 2.820.877 antes y 2.741.906 después de eliminar duplicados por Identity (2,8 %)
Completitud: ningún intervalo devolvió 5.000 ni 50.000 registros; recuento por hora sin huecos
Primer intento descartado (L04_EV05_UAL_primer_intento.csv): truncado a 50.000 registros; se conserva y se documenta
Fecha de adquisición: 26/01/2027, de 17:00 a 18:50 UTC. Adquirido por: (analista)
SHA-256: (de cada CSV)
```

## 7. Reglas con y sin `-IncludeHidden`

En tu tenant verás que `Get-InboxRule` muestra las dos reglas, pero `Get-InboxRule -IncludeHidden` añade además reglas del sistema (como la de correo no deseado) y cualquier regla oculta o creada con MAPI. La regla creada con `New-InboxRule` aparece en el UAL como `New-InboxRule` (registro `ExchangeAdmin`); la creada desde Outlook en la web también aparece como `New-InboxRule`, y la de Outlook de escritorio, como `UpdateInboxRules`. Lo estudiarás en el capítulo 14.

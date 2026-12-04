# Solución del laboratorio 18: la exfiltración de SharePoint

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Línea base

```kql
UALbase | where Operation == "FileDownloaded" | summarize n=count() by UserIds, bin(CreationDate, 1h)
| summarize p50=percentile(n, 50), p95=percentile(n, 95), p99=percentile(n, 99), max=max(n)
```

11.072 descargas en el tenant del 1 al 26 de enero, en 6.837 pares usuario-hora. Sin la ráfaga de nvera del 18/01, el **percentil 99 es 6 descargas por usuario y hora**; la mediana, 1.

## 2. Ráfagas

Los pares usuario-hora con más descargas:

| Usuario | Hora (UTC) | Descargas |
| --- | --- | --- |
| nvera | 2027-01-18 17:00 | 1.412 |
| nvera | 2027-01-18 18:00 | 64 |
| pgarcia | 2027-01-08 14:00 | 18 |
| cmunozc | 2027-01-12 11:00 | 17 |
| pgarcia | 2027-01-08 09:00 | 16 |
| pgarcia | 2027-01-08 10:00 | 16 |
| mcanovas | 2027-01-15 14:00 | 16 |
| dmoreno | 2027-01-26 09:00 | 16 |

Las dos horas de nvera del 18/01 (17:00 y 18:00) están **dos órdenes de magnitud** por encima del percentil 99. Las siguientes no pasan de 18 descargas en una hora: personas de Finanzas y de otros departamentos en días de cierre o auditoría, en horario laboral, desde la sede o su casa y con su portátil. Nada se acerca a la ráfaga de nvera. No hay ráfagas en las cuentas de Inés ni de Andrea; en el OneDrive de Inés solo están los 9 `FileAccessed` del 07/01 (laboratorio 13).

## 3. La ráfaga del 18/01 por tipo, carpeta y minuto

Operaciones de nvera en el periodo: FileDownloaded 1.483, PageViewed 61, FilePreviewed 48, FileAccessed 7, FileModified 5 (los registros legítimos de Nicolás son de antes del 11/01, cuando empezó su permiso).

| Franja UTC | Operación | Carpeta | Registros |
| --- | --- | --- | --- |
| 17:05–17:58 | PageViewed | - | 61 |
| 17:05–17:10 | FilePreviewed | Bancos, Proveedores, Tesoreria, Nominas_2026 | 46 |
| 17:11–17:14 | FileDownloaded | Bancos | 87 |
| 17:19–17:22 | FileDownloaded | Proveedores | 136 |
| 17:26–17:33 | FileDownloaded | Tesoreria | 111 |
| 17:41–17:45 | FileDownloaded | Nominas_2026 | 1.064 |
| 17:52–17:58 | FileDownloaded (repetidas) | Bancos, Proveedores | 14 |
| 18:10–18:40 | FileDownloaded (aplicación) | Contratos, Comite_Riesgos | 64 |

Los minutos 17:52–17:58 son 14 **descargas repetidas** de Bancos y Proveedores (reintentos, la última `Proveedores_Maestro.xlsx` a las 17:58:40). Al contar ficheros, cuéntalos una vez.

## 4. Ficheros y bytes

Por `ListItemUniqueId`, ficheros distintos:

| Vía | Carpeta | Ficheros distintos | MB |
| --- | --- | --- | --- |
| Navegador | Bancos | 87 | 140 |
| Navegador | Proveedores | 136 | 96 |
| Navegador | Tesoreria | 111 | 210 |
| Navegador | Nominas_2026 | 1.064 | 1.660 |
| PDF Sync Assistant | Contratos | 40 | 29 |
| PDF Sync Assistant | Comite_Riesgos | 24 | 8 |
| **Total** |  | **1.462** | **2,14 GB** |

## 5. Las descargas de la aplicación

- **UAL**: `ApplicationId` = 3b8f6d1e-5a0c-4e27-9c71-8d2f4a6b9e03 y `ApplicationDisplayName` = PDF Sync Assistant, `UserAgent` = `python-requests/2.32.3`, `ClientIP` = 203.0.113.91 y `AADSessionId` de la sesión de la aplicación. Las del navegador llevan `ApplicationId` vacío, un agente de Chrome en Windows y las IP residenciales.
- **Graph**: cada fichero son dos peticiones, `GET /sites/{site}/drive/items/{id}/content` (302) y `GET .../drive/items/{id}` (200, con el tamaño). El `{id}` es el `DriveItemId` del inventario. Antes, a las 18:09:30–18:10:56, hay cinco búsquedas en OneDrive y cinco en el sitio (`nóminas`, `IBAN`, `banco`, `contrato`, `confidencial`).

## 6. Lo que no se llevó

nvera, como los otros diez miembros, tenía **Editar** sobre todo el sitio, sin permisos propios en ninguna carpeta. No se descargó nada de: Facturas_Emitidas (420 ficheros, 610 MB), Presupuestos (55 ficheros, 70 MB), Auditoria_2025 (140 ficheros, 380 MB), Cierre_2026 (76 ficheros, 120 MB), Impuestos (98 ficheros, 150 MB), ni de los 8 ficheros restantes de Contratos y los 6 de Comite_Riesgos. El atacante eligió: dinero (bancos, tesorería, proveedores), personas (nóminas) y, por la aplicación, lo confidencial.

## 7. Compartir y sincronizar

No hay `SharingSet`, `AnonymousLinkCreated`, `CompanyLinkCreated`, `SharingInvitationCreated`, `AddedToSecureLink` ni `FileSyncDownloadedFull` en el volcado de nvera, y el sitio no tiene enlaces activos ni permite compartir fuera (`Finanzas_permisos.json`). **No hubo** enlaces, invitaciones ni sincronización: descarga directa por el navegador y por Graph.

## 8. Párrafo para el informe

> El 18 de enero de 2027, entre las 17:05 y las 18:40 UTC, el atacante, con la cuenta de Nicolás Vera (de permiso desde el 11 de enero), descargó **1.462 ficheros distintos (2,14 GB)** del sitio de SharePoint «Finanzas»: 1.398 mediante el navegador, desde una conexión residencial española, de las carpetas Bancos, Proveedores, Tesoreria y Nominas_2026, y 64 mediante la aplicación PDF Sync Assistant, desde un servidor en Alemania, de Contratos y Comite_Riesgos. La lista procede del registro unificado de auditoría (operación `FileDownloaded`) unida al inventario del sitio, y coincide con los registros de Microsoft Graph. No se crearon enlaces de uso compartido, invitaciones ni sincronizaciones. Las nóminas de 2026 contienen datos personales y bancarios de toda la plantilla, por lo que la notificación a la autoridad de control debe completarse con este dato.

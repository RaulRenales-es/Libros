# Solución del laboratorio 13: desmontar AuditData

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Registros por carga de trabajo, tipo y operación

5.762 registros. Crea la tabla con `L13_ual_tabla.kql`, carga el CSV y usa la vista `UALn()`:

```kql
UALn() | summarize n=count() by Workload, RecordType, Operation | order by n desc
```

| Workload | RecordType | Operation | Registros |
| --- | --- | --- | --- |
| Exchange | ExchangeItemAggregated | MailItemsAccessed | 4.506 |
| Exchange | ExchangeItem | Send | 375 |
| MicrosoftTeams | MicrosoftTeams | MessageSent | 280 |
| AzureActiveDirectory | AzureActiveDirectoryStsLogon | UserLoggedIn | 169 |
| Exchange | ExchangeItemGroup | MoveToDeletedItems | 147 |
| SharePoint | SharePointFileOperation | FileAccessed | 71 |
| Exchange | ExchangeItemGroup | SoftDelete | 49 |
| SharePoint | SharePointFileOperation | FileDownloaded | 42 |
| MicrosoftTeams | MicrosoftTeams | TeamsSessionStarted | 40 |
| SharePoint | SharePointFileOperation | FilePreviewed | 39 |
| SharePoint | SharePointFileOperation | FileModified | 33 |
| OneDrive | SharePointFileOperation | FileAccessed | 9 |
| Exchange | ExchangeAdmin | New-InboxRule | 2 |

## 2. IP normalizadas

`ClientIP` llega en tres formas: IPv4 con puerto (`192.0.2.10:52311`), IPv6 entre corchetes con puerto (`[2001:db8:4a1c:7::51]:40112`) y sin puerto en los registros de Entra ID y Teams. Quita el puerto y los corchetes (la función de la vista lo hace) y agrupa:

| IP | Registros | Qué es |
| --- | --- | --- |
| 203.0.113.91 | 1.821 | servidor de la aplicación |
| 192.0.2.10 | 1.579 | sede |
| 2001:db8:4a1c:7::51 | 952 | proxy residencial |
| 2001:db8:4a1c:9::7 | 514 | proxy residencial |
| 2001:db8:4a1c:b::23 | 403 | proxy residencial |
| 192.0.2.77 | 254 | casa de Inés |
| 203.0.113.88 | 225 | reutilización (alojamiento DE) |
| 2001:db8:5100:3b6::f1 | 1 | red móvil |
| 2001:db8:5100:37d::4b | 1 | red móvil |
| 2001:db8:5200:3cc::b2 | 1 | red móvil |
| 2001:db8:5300:22f::a8 | 1 | red móvil |
| 2001:db8:5200:3c2::1c | 1 | red móvil |
| 2001:db8:5100:1f4::ed | 1 | red móvil |
| 2001:db8:5100:260::f8 | 1 | red móvil |
| 2001:db8:5200:29c::a6 | 1 | red móvil |
| 2001:db8:5200:32::69 | 1 | red móvil |
| 2001:db8:5300:15f::63 | 1 | red móvil |
| 2001:db8:5300:316::29 | 1 | red móvil |
| 2001:db8:5200:aa::3a | 1 | red móvil |
| 2001:db8:5300:3c7::9a | 1 | red móvil |
| 2001:db8:5100:386::38 | 1 | red móvil |

## 3. AppAccessContext

```kql
UALn() | summarize total=count(), con=countif(isnotempty(AADSessionId) or isnotempty(ClientAppId)) | extend pct = round(100.0 * con / total, 1)
```

5.271 de 5.762 registros (91,5 %) traen `AADSessionId` o `ClientAppId`. Los traen las operaciones de buzón (`MailItemsAccessed`, `Send`, `MoveToDeletedItems`, `SoftDelete`) y las de SharePoint/OneDrive. No lo traen `UserLoggedIn`, los cmdlets de Exchange (`New-InboxRule`) ni Teams.

## 4. Sesiones legítimas y maliciosas

El volcado tiene 26 sesiones. Son **maliciosas** 15: la robada el 07/01, la de la aplicación y una por día del dispositivo registrado:

| sessionId | Primer – último inicio | IP | Dispositivo | Clase |
| --- | --- | --- | --- | --- |
| `a7f3c2e1-58b4-4d0a-9e6f-1c2d3b4a5f60` | 07/01 08:03:51 – 07/01 09:41:17 | 198.51.100.44, 203.0.113.88 | (sin dispositivo) | Maliciosa |
| `45399eb5-a0bf-ad9c-095e-7ddbb6e55fcf` | 07/01 09:18:40 – 26/01 18:57:12 | 203.0.113.91 | (sin dispositivo) | Maliciosa |
| `2fb0ac53-0bfd-106d-daf0-e0a6c8667985` | 08/01 07:52:14 – 08/01 15:02:54 | 2001:db8:4a1c:7::51 | DESKTOP-K7Q2MV9 | Maliciosa |
| `3561542f-3ad0-c6e3-61f7-58de1fe9f979` | 11/01 08:03:22 – 11/01 13:48:35 | 2001:db8:4a1c:7::51 | DESKTOP-K7Q2MV9 | Maliciosa |
| `0341064b-e263-cfaa-e82e-ee360c692cb4` | 12/01 07:46:41 – 12/01 13:45:39 | 2001:db8:4a1c:9::7 | DESKTOP-K7Q2MV9 | Maliciosa |
| `370ef031-7956-28b7-0ba2-32e23ccde64d` | 13/01 07:58:52 – 13/01 14:41:12 | 2001:db8:4a1c:7::51 | DESKTOP-K7Q2MV9 | Maliciosa |
| `4ec3000d-63bd-8c56-734a-567a0e87eca0` | 14/01 07:43:19 – 14/01 14:46:14 | 2001:db8:4a1c:9::7 | DESKTOP-K7Q2MV9 | Maliciosa |
| `8d00f603-00b8-1906-17e1-e895706a2246` | 15/01 07:44:51 – 15/01 14:26:51 | 2001:db8:4a1c:7::51 | DESKTOP-K7Q2MV9 | Maliciosa |
| `dfb5d6a5-bbc7-87d0-1404-5ea7ae794d2e` | 18/01 07:50:14 – 18/01 15:50:32 | 2001:db8:4a1c:b::23 | DESKTOP-K7Q2MV9 | Maliciosa |
| `2d800ed6-12ff-a983-d0bf-1c61ae2f06a2` | 19/01 07:55:49 – 19/01 15:21:02 | 2001:db8:4a1c:9::7 | DESKTOP-K7Q2MV9 | Maliciosa |
| `589f7ec5-8176-6c6b-78a3-7461298a0957` | 20/01 07:55:38 – 20/01 14:47:07 | 2001:db8:4a1c:b::23 | DESKTOP-K7Q2MV9 | Maliciosa |
| `9518123a-d272-8f0e-fb8b-ede81ff26965` | 21/01 07:57:30 – 21/01 15:30:15 | 2001:db8:4a1c:7::51 | DESKTOP-K7Q2MV9 | Maliciosa |
| `b8edfffc-0f98-dbbd-6969-877ed9a4e5b9` | 22/01 07:37:54 – 22/01 15:54:08 | 2001:db8:4a1c:9::7 | DESKTOP-K7Q2MV9 | Maliciosa |
| `9c94654f-80fa-4790-f23b-bcfbc538bb0c` | 25/01 07:47:16 – 25/01 15:08:34 | 2001:db8:4a1c:b::23 | DESKTOP-K7Q2MV9 | Maliciosa |
| `0d1a4a9d-7f1a-fc69-ff23-e9cdc99d9c86` | 26/01 07:45:41 – 26/01 14:20:00 | 2001:db8:4a1c:7::51 | DESKTOP-K7Q2MV9 | Maliciosa |

Las otras 11 son legítimas: el portátil `CIT-` de Inés desde la sede (192.0.2.10) o su casa (192.0.2.77) y su móvil desde la red móvil. Criterio: IP de alojamiento o de proxy residencial **y** dispositivo `DESKTOP-K7Q2MV9` o sin dispositivo, o aplicación PDF Sync Assistant.

Propagadas al UAL por `AADSessionId` (y `ClientAppId` = `3b8f6d1e-5a0c-4e27-9c71-8d2f4a6b9e03` para la aplicación), quedan 3.907 registros maliciosos:

| Operación | Registros |
| --- | --- |
| MailItemsAccessed | 3.774 |
| Send | 42 |
| MoveToDeletedItems | 41 |
| SoftDelete | 41 |
| FileAccessed | 9 |

Con los 6 registros sin contexto del apartado 8 (sin contar los dos `TeamsSessionStarted`), salen los **3.913** del libro.

## 5. La mañana del 7 de enero

| Hora UTC | Operación | Detalle |
| --- | --- | --- |
| 08:09:41 | `UserLoggedIn` | Desde 203.0.113.88, OfficeHome |
| 08:12:03–08:40:55 | `MailItemsAccessed` | 214 elementos, tipo Bind, cliente OWA, `AADSessionId` = a7f3c2e1-58b4-4d0a-9e6f-1c2d3b4a5f60 |
| 08:47:19 | `New-InboxRule` | Regla `..`, cliente OWA |
| 09:05:02–09:12:14 | `FileAccessed` | 9 ficheros del OneDrive de Inés: Extensiones_Citrimed_2026.xlsx, Organigrama_Finanzas.pdf, Calendario_cierre_2026.xlsx, Contactos_proveedores.xlsx, Plantilla_remesa.xlsx, Firma_correo_Ines.docx, Procedimiento_pagos.docx, Vacaciones_2027.xlsx, Notas_reunion_diciembre.docx |

## 6. Los Send maliciosos y sus borrados

42 `Send` maliciosos, 41 `MoveToDeletedItems` y 41 `SoftDelete`. Une por `InternetMessageId`: todos los enviados tienen su borrado salvo **uno**: 20/01 08:47:19, «RE: Pago anticipado facturas enero – cierre de ejercicio», a Sergio, desde Outlook en la web. Es el que el atacante olvidó borrar y el que Inés podría haber visto en Elementos enviados.

## 7. Cliente de cada Send

| Hora UTC | Asunto | ClientInfoString | ClientAppId | Vía |
| --- | --- | --- | --- | --- |
| 12/01 10:22:41 | RE: Facturas pendientes diciembre – actualización de datos b | `Client=REST;Client=RESTSystem;;` | 3b8f6d1e-5a0c-4e27-9c71-8d2f4a6b9e03 | PDF Sync (Graph) |
| 13/01 09:08:44 | RE: Facturas pendientes diciembre – actualización de datos b | `Client=OWA;Action=ViaProxy` | - | Outlook en la web, dispositivo registrado |
| 19/01 08:14:12 | RE: Pago anticipado facturas enero – cierre de ejercicio | `Client=REST;Client=RESTSystem;;` | 3b8f6d1e-5a0c-4e27-9c71-8d2f4a6b9e03 | PDF Sync (Graph) |
| 20/01 08:47:19 | RE: Pago anticipado facturas enero – cierre de ejercicio | `Client=OWA;Action=ViaProxy` | - | Outlook en la web, dispositivo registrado |

Más los 38 del phishing interno del 15/01 (07:40:04–07:51:49), todos con `Client=REST` y `ClientAppId` de PDF Sync. En total, 40 por la aplicación y 2 desde Outlook en la web (13/01 y 20/01).

## 8. Registros maliciosos sin AppAccessContext

Sí, 8: UserLoggedIn (1), New-InboxRule (2), TeamsSessionStarted (2), MessageSent (3). Se atribuyen por:

- **IP y hora**: el `UserLoggedIn` y la regla `..` del 07/01 salen de 203.0.113.88, la IP de la sesión robada, en la misma ventana; la regla `...` del 15/01 y los mensajes de Teams, de los proxies residenciales en los minutos en que el dispositivo registrado está activo.
- **Contenido**: la regla `..` mueve el correo de Van Dijk, que es el objetivo del fraude; los mensajes de Teams a Sergio insisten en el cambio de banco (laboratorio 19).
- **Ausencia de lo legítimo**: a esas horas los dispositivos de Inés no tienen ninguna sesión.

Teams, además, registra `TeamsSessionStarted` (2, el 13 y el 20/01) que la tabla de 3.913 del libro no cuenta; en este volcado aparecen.

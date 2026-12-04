# Solución del laboratorio 1: el plan de preservación

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Verificación

Calcula el SHA-256 de cada fichero (`Get-FileHash` en PowerShell o `sha256sum`) y compáralo con la línea `SHA-256` del `MANIFIESTO.txt` y con `SHA256SUMS.txt`. Deben coincidir los cinco. Si alguno no coincide, no se trabaja con él: se pide de nuevo.

## 2. Licencias y retenciones

En el resumen al final de `L01_EV10_licencias.csv` hay 310 licencias **Microsoft 365 E3** asignadas y 330 **Microsoft 365 F3**. No hay ninguna de Entra ID P2, Defender para Office 365 ni Audit Premium. Las dos licencias incluyen el plan `AAD_PREMIUM` (Entra ID P1) y `M365_AUDIT_PLATFORM` (Audit Standard).

| Fuente | Retención en Citrimed |
| --- | --- |
| Inicios de sesión de Entra ID | 30 días en el portal y la API (P1); 90 días en `stcitrimedlogs` |
| Auditoría de Entra ID | 30 días (P1); 90 días en `stcitrimedlogs` |
| Actividad de Microsoft Graph | Solo la exportada: 90 días en `stcitrimedlogs` desde el 14/07/2026 |
| Registro unificado de auditoría | 180 días (Audit Standard, directiva predeterminada) |
| Seguimiento de mensajes | 90 días |
| Detecciones de Identity Protection | 90 días, con información limitada (P1) |
| Elementos recuperables | 14 días por defecto; la retención por litigio los conserva mientras esté activa |

## 3. Configuración de diagnóstico

Una sola configuración, `diag-to-storage`, creada el 14/07/2026 por un técnico de SoporteNet (`mferrandis@soportenetlevante.example`), hacia la cuenta de almacenamiento `stcitrimedlogs`. Categorías habilitadas: `AuditLogs`, `SignInLogs`, `NonInteractiveUserSignInLogs`, `ServicePrincipalSignInLogs` y `MicrosoftGraphActivityLogs`. La retención no está en la configuración de diagnóstico (`retentionPolicy.enabled = false`), sino en una regla de ciclo de vida de la cuenta, `borrar-90-dias`, que borra los blobs 90 días después de su última modificación.

Categorías importantes que no se exportan: `RiskyUsers` y `UserRiskEvents` (riesgo de Identity Protection), `ManagedIdentitySignInLogs`, `ProvisioningLogs` y `EnrichedOffice365AuditLogs`. Tampoco hay copia del UAL ni del seguimiento de mensajes, que no salen por esta vía. Además, la cuenta no tiene ni inmutabilidad ni eliminación temporal (*soft delete*): un administrador con permisos sobre la suscripción podría borrar los registros sin dejar copia.

## 4. Horas locales a UTC

En enero, la hora peninsular es UTC+1. Resta una hora:

| Nota | Hora local | UTC |
| --- | --- | --- |
| Llamada de Joost a Marta | 09:30 | 08:30 |
| Descubrimiento en el ERP | 11:10 | 10:10 |
| Llamada al banco | 11:45 | 10:45 |
| Llamada a Faro | 12:30 | 11:30 |
| Cambio del IBAN por Sergio (13/01) | ~10:40 | ~09:40 |
| Pago 1 (14/01) | 12:30 | 11:30 |
| Pago 2 (21/01) | 10:15 | 09:15 |
| Clic de Inés (07/01) | ~09:00 | ~08:00 (en los registros, 08:03) |
| Llegada de Faro | 16:00 | 15:00 |
| Inicio de la preservación | 16:20 | 15:20 |

Anota siempre que estas horas son recuerdos: tienen la precisión de un recuerdo y habrá que contrastarlas con los registros.

## 5. Lo más antiguo que se puede consultar a las 15:20 UTC del 26/01

- **Portal y API (30 días):** desde el 27/12/2026 a las 15:20 UTC. Lo anterior ya no se puede pedir a Microsoft. Los registros del 27/12 desaparecerán en las próximas horas.
- **Cuenta de almacenamiento (90 días desde la última modificación del blob):** aproximadamente desde el 28/10/2026. Como los ficheros `PT1H.json` se escriben por horas, el límite exacto depende de la fecha de modificación de cada blob. La exportación empezó el 14/07/2026, pero lo anterior al 28/10 ya lo ha borrado la regla de ciclo de vida.

## 6. Plan de preservación

0. **Retención por litigio** en los buzones de inavarro, mrobles y sparedes (y, cuando se sepa, en los demás afectados). Modifica el tenant pero no destruye nada y protege todo lo demás.
1. **Inicios de sesión de Entra ID** (interactivos y no interactivos) por la API, de los últimos 30 días. Es lo que antes caduca.
2. **Auditoría de Entra ID** (30 días).
3. **Configuración de las cuentas sospechosas y del tenant**: reglas con `-IncludeHidden`, reenvíos, permisos de buzón, métodos, dispositivos, aplicaciones y concesiones, directivas de acceso condicional. La contención la cambiará en pocas horas.
4. **Cuenta de almacenamiento `stcitrimedlogs`** completa. Caduca a los 90 días, pero es lo único que conserva los inicios de sesión anteriores al 27/12 y la actividad de Graph, y puede borrarla cualquiera con permisos en la suscripción.
5. **Registro unificado de auditoría** desde el 01/12/2026 (180 días).
6. **Seguimiento de mensajes** (90 días).
7. **Contenido de buzones y chats con eDiscovery**, que puede esperar porque la retención por litigio ya lo protege.

El orden sigue la caducidad y el riesgo de modificación, no la importancia.

## 7. Cadena de custodia de la primera exportación

Ejemplo válido para la primera línea:

| Campo | Valor |
| --- | --- |
| ID_Evidencia | EV-01-A |
| Descripción | Inicios de sesión interactivos de Entra ID, últimos 30 días |
| Origen | Entra ID, tenant `7d3e9a10-4c2b-4f6e-9a51-2b8c0e7f1a44` |
| Herramienta y versión | Microsoft Graph PowerShell 2.25.0 (o Microsoft-Extractor-Suite con su versión) |
| Orden exacta | `Get-MgAuditLogSignIn -All -Filter "createdDateTime ge 2026-12-27T15:20:00Z" \| ConvertTo-Json -Depth 10` |
| Filtro y periodo | Todos los usuarios, 27/12/2026 15:20 – 26/01/2027 15:50 UTC |
| Fecha y hora UTC | 26/01/2027 15:52 |
| Adquirido por | Nombre del analista, cuenta `faro.ir@citrimed.example`, estación Faro-WS02 |
| SHA-256 | El calculado sobre el fichero resultante |
| Custodia | Copia en la carpeta cifrada EV-01; firma del analista y de Clara Ibáñez |

## 8. Contención que destruye evidencias

| Acción | Qué destruye | Qué copiar antes |
| --- | --- | --- |
| Borrar las reglas de bandeja de entrada | La configuración de la regla (condiciones, acciones, carpeta destino) | `Get-InboxRule -IncludeHidden \| ConvertTo-Json` de cada buzón, con hash |
| Eliminar los métodos de autenticación del atacante | El nombre del dispositivo, la fecha de creación y los identificadores del método | `Get-MgUserAuthenticationMethod` de las cuentas afectadas |
| Borrar el dispositivo registrado o la aplicación | El objeto con su deviceId, fechas y propietario; la entidad de servicio y sus concesiones | Exportar el dispositivo, sus propietarios, la entidad de servicio y `oauth2PermissionGrants` |
| Bloquear o borrar la cuenta, restablecer el buzón | La sesión «viva» y, si se borra, el buzón entero | Retención por litigio antes, y exportar la configuración del buzón |

Por eso Clara pidió esperar: «Primero se copia, después se toca».

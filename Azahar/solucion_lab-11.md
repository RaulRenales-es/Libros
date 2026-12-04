# Solución del laboratorio 11: la aplicación del atacante

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Entidades de servicio por propietario

```
jq -r 'group_by(.appOwnerOrganizationId)[] | "\(.[0].appOwnerOrganizationId) \(length)"' L11_EV06_service_principals.json
jq -r '.[] | select(.appOwnerOrganizationId != "f8cdef31-a31e-4b4a-93e4-5f571e91255a" and .appOwnerOrganizationId != "7d3e9a10-4c2b-4f6e-9a51-2b8c0e7f1a44" and .verifiedPublisher.displayName == null) | [.displayName,.appId,.createdDateTime] | @tsv' L11_EV06_service_principals.json
```

25 de Microsoft (`f8cdef31-a31e-4b4a-93e4-5f571e91255a`), 1 propia (el ERP) y **67 de terceros**. De estas, **2 sin editor verificado**: SmartCalendar Sync (creada 2025-04-09), PDF Sync Assistant (creada 2027-01-07).

## 2. Concesiones con permisos de correo o ficheros

| Aplicación | Tipo | Usuario | Permisos | Creada | Valoración |
| --- | --- | --- | --- | --- | --- |
| Adobe Acrobat | AllPrincipals | toda la organización | `User.Read Files.Read.All` | 2023-05-11 | Legítima |
| AgroGestión ERP Connector | Principal | jmarin@citrimed.example | `User.Read Mail.Send` | 2022-06-01 | Legítima |
| PDF Sync Assistant | Principal | inavarro@citrimed.example | `Mail.ReadWrite Mail.Send Files.Read.All User.Read offline_access` | 2027-01-07 | Maliciosa |
| PDF Sync Assistant | Principal | asoto@citrimed.example | `Mail.ReadWrite Mail.Send Files.Read.All User.Read offline_access` | 2027-01-15 | Maliciosa |
| PDF Sync Assistant | Principal | nvera@citrimed.example | `Mail.ReadWrite Mail.Send Files.Read.All User.Read offline_access` | 2027-01-18 | Maliciosa |

Las legítimas son aplicaciones conocidas, de editores verificados, autorizadas hace años y en uso: Adobe Acrobat (ficheros), el conector del ERP (envío de facturas), WeTransfer para Outlook. Las tres de PDF Sync Assistant tienen `consentType` = `Principal` (consentimiento de usuario, no de administrador) y los permisos más peligrosos del catálogo delegado: leer, escribir y enviar correo, leer todos los ficheros a los que llega el usuario y `offline_access`, que da un token de actualización.

## 3. PDF Sync Assistant

- `appId`: `3b8f6d1e-5a0c-4e27-9c71-8d2f4a6b9e03`
- Tenant propietario (`appOwnerOrganizationId`): `9e4c2a71-d3b8-4f05-8a1e-6c7b2d9f4e30`, un tenant ajeno, el del atacante.
- Dirección de respuesta: `https://pdfsync-app.example/auth/callback`
- Entidad de servicio creada en Citrimed: **2027-01-07T09:18:05Z**
- Editor: no verificado (`publisherName` = `pdfsync-app`).

## 4. Los tres consentimientos

| Hora UTC | Usuario | IP | Permisos | ¿Administrador? |
| --- | --- | --- | --- | --- |
| 07/01 09:18:06 | inavarro@citrimed.example | 203.0.113.88 | Mail.ReadWrite, Mail.Send, Files.Read.All, User.Read, offline_access | No (`IsAdminConsent` = False, `OnBehalfOfAll` = False) |
| 15/01 08:26:37 | asoto@citrimed.example | 203.0.113.88 | Mail.ReadWrite, Mail.Send, Files.Read.All, User.Read, offline_access | No (`IsAdminConsent` = False, `OnBehalfOfAll` = False) |
| 18/01 18:02:19 | nvera@citrimed.example | 2001:db8:4a1c:9::7 | Mail.ReadWrite, Mail.Send, Files.Read.All, User.Read, offline_access | No (`IsAdminConsent` = False, `OnBehalfOfAll` = False) |

El primero, a las 09:18:05 del 07/01, viene precedido de `Add service principal` (la aplicación no existía en el tenant) y `Add delegated permission grant`, los tres con el mismo `correlationId`. Los de Andrea y Nicolás solo añaden su concesión. Los tres desde sesiones del atacante: la sesión robada de Inés, la de Andrea y la del TAP de Nicolás.

## 5. Desde dónde y cuándo actúa

9.312 inicios de sesión no interactivos correctos, **todos desde 203.0.113.91** (AS64502, Nordhost, Frankfurt), agente `python-requests/2.32.3`, recurso Microsoft Graph: inavarro 4.648, asoto 2.739, nvera 1.925. Primer registro: 07/01 09:18:40. Último correcto: 26/01 18:57:12.

Funciona **las 24 horas**: la hora con menos actividad tiene 346 registros y la que más, 449. 2.876 registros son de sábado o domingo. Entre renovaciones de un mismo usuario pasan, en la mediana, 4 minutos. El atacante humano, en cambio, trabaja con el dispositivo registrado de 07:37 a 15:54 UTC, de lunes a viernes, desde los proxies residenciales españoles. Dos ritmos: el de una persona y el de un programa en un servidor.

Después de la contención hay **19 intentos fallidos** con 50173 (concesión revocada), el primero el 26/01 22:12:06 y el último el 27/01 12:17:57.

## 6. Configuración de consentimiento

`permissionGrantPoliciesAssigned` = `ManagePermissionGrantsForSelf.microsoft-user-default-legacy`: **cualquier usuario podía consentir cualquier aplicación**, también de editores no verificados y con permisos de correo. Sin flujo de aprobación (`adminConsentRequestPolicy.isEnabled` = false). Propuesta: `microsoft-user-default-low` (solo editores verificados y permisos clasificados como de bajo impacto) o, mejor aún en una empresa de este tamaño, desactivar el consentimiento de usuario y activar el flujo de solicitud al administrador. Es lo que hizo Pablo en el paso 12 de la contención.

## 7. ¿Por qué no bastaba con cambiar la contraseña?

Porque la aplicación no usa la contraseña. Tiene un **token de actualización** propio (`offline_access`) emitido a su nombre para cada usuario, que renueva cada pocos minutos desde su servidor. Un cambio de contraseña no invalida por sí solo los tokens de actualización de aplicaciones confidenciales ni la concesión. Para cortarla hay que **revocar las sesiones** de los usuarios (que invalida los tokens de actualización), **eliminar las concesiones** y **deshabilitar la entidad de servicio**. Es exactamente lo que se ve después de la contención: los 50173.

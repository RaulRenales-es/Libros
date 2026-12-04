# Solución del laboratorio 6: seguir la sesión robada

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. La sesión robada

```
union SigninLogs, AADNonInteractiveUserSignInLogs
| where SessionId == "a7f3c2e1-58b4-4d0a-9e6f-1c2d3b4a5f60"
| summarize n=count(), primero=min(TimeGenerated), ultimo=max(TimeGenerated) by Category, IPAddress, UserAgent
```

El `sessionId` sale del inicio de sesión de las 08:03:51 (laboratorio 5). Lo comparten **420 registros**: 6 interactivos y 414 no interactivos.

| Tipo | IP | Registros | Primero | Último |
| --- | --- | --- | --- | --- |
| Interactivo | `198.51.100.44` | 3 | 08:03:38 | 08:03:55 |
| Interactivo | `203.0.113.88` | 3 | 08:09:35 | 09:17:52 |
| No interactivo | `203.0.113.88` | 414 | 08:10:07 | 09:41:17 |

## 2. Del robo a la reutilización

Robo a las 08:03:51 (08:03:55 con la respuesta a «mantener la sesión»). Primera reutilización a las **08:09:35**: **5 minutos y 44 segundos** después. Desde **203.0.113.88**, **AS64502 Nordhost GmbH** (alojamiento, Frankfurt), con el agente de usuario `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36`: Chrome 131 en Linux. No es el Edge de Windows de Inés.

## 3. El detalle de autenticación

`authenticationDetails` dice `Previously satisfied` con `First factor requirement satisfied by claim in the token` y **`MFA requirement satisfied by claim in the token`**. No hubo contraseña ni notificación: el atacante presentó la cookie de sesión robada, que ya llevaba la reclamación de MFA del inicio de sesión de las 08:03:51. Por eso CA01 dio `success` sin que nadie aprobara nada. `incomingTokenType` es `none` y no hay dispositivo.

## 4. Aplicaciones y recursos de la sesión robada

| Aplicación | Recurso | Registros |
| --- | --- | --- |
| One Outlook Web | Office 365 Exchange Online | 244 |
| One Outlook Web | Microsoft Graph | 72 |
| OfficeHome | Office 365 Exchange Online | 43 |
| OfficeHome | Microsoft Graph | 30 |
| OfficeHome | Office 365 SharePoint Online | 24 |
| OfficeHome | OfficeHome | 4 |
| My Signins | Microsoft Graph | 1 |
| PDF Sync Assistant | Microsoft Graph | 1 |
| Microsoft Authentication Broker | Device Registration Service | 1 |

Entre las 08:10 y las 09:40 hay **412 no interactivos** contra Exchange Online, Microsoft Graph y SharePoint (One Outlook Web y OfficeHome). Destacan tres registros que no son rutina:

- **09:01:58**, interactivo en **My Signins**: la página de información de seguridad. Minutos después (09:02:44) se registra un Authenticator nuevo (capítulo 7).
- **09:17:52**, interactivo en **PDF Sync Assistant**: el consentimiento a la aplicación (capítulo 11).
- **09:31:05**, no interactivo de **Microsoft Authentication Broker** contra **Device Registration Service**: el token para registrar un dispositivo (capítulo 10).

El **último uso** es a las **09:41:17** (One Outlook Web → Exchange Online). Después, la sesión no vuelve a aparecer.

## 5. La actividad legítima de Inés en la misma franja

Desde `192.0.2.10` (sede), con `CIT-FIN-L014`, PRT y sus propias sesiones:

| Hora UTC | Aplicación | Sesión |
| --- | --- | --- |
| 07:52:06 | Windows Sign In | `095ce64a…` |
| 08:12:09 | Microsoft Office | `095ce64a…` |
| 08:15:31 | Microsoft Teams | `095ce64a…` |
| 08:30:02 | ERP Citrimed (AgroGestión) | `095ce64a…` |
| 10:20:36 | OfficeHome | `095ce64a…` |
| 12:38:01 | Windows Sign In | `095ce64a…` |

Se distinguen por cinco atributos a la vez: IP (sede frente a 203.0.113.88), sistema autónomo (AS64496 frente a AS64502), dispositivo (`CIT-FIN-L014` conforme frente a ninguno), agente de usuario (Edge/Outlook/Teams en Windows frente a Chrome en Linux) y `sessionId`. Además, los no interactivos legítimos de Inés llegan con `incomingTokenType` = `primaryRefreshToken` y los del atacante con `none`. Durante hora y media, dos personas usaron la cuenta a la vez.

## 6. Sesiones desde IP ajenas a Inés a partir del 8 de enero

El volcado tiene 7867 registros en **16 `sessionId` distintos**:

| Sesión | Primero | Último | Registros | IP | Dispositivo | Valoración |
| --- | --- | --- | --- | --- | --- | --- |
| `45399eb5…` | 08/01 00:00:55 | 26/01 22:12:06 | 4499 | `203.0.113.91` | - | Atacante (aplicación) |
| `efa07884…` | 08/01 07:37:48 | 21/01 23:46:51 | 41 | `2001:db8:5000:135::81`, `2001:db8:5100:109::ea`, `2001:db8:5100:386::38` … | SM-A546B | Legítima (móvil de Inés) |
| `2fb0ac53…` | 08/01 07:54:34 | 08/01 15:02:54 | 254 | `2001:db8:4a1c:7::51` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `3561542f…` | 11/01 08:04:42 | 11/01 13:48:35 | 256 | `2001:db8:4a1c:7::51` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `0341064b…` | 12/01 07:47:46 | 12/01 13:45:39 | 257 | `2001:db8:4a1c:9::7` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `370ef031…` | 13/01 08:04:47 | 13/01 14:41:12 | 255 | `2001:db8:4a1c:7::51` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `4ec3000d…` | 14/01 07:48:13 | 14/01 14:46:14 | 257 | `2001:db8:4a1c:9::7` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `8d00f603…` | 15/01 07:46:40 | 15/01 14:26:51 | 256 | `2001:db8:4a1c:7::51` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `dfb5d6a5…` | 18/01 07:51:20 | 18/01 15:50:32 | 254 | `2001:db8:4a1c:b::23` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `2d800ed6…` | 19/01 07:57:09 | 19/01 15:21:02 | 256 | `2001:db8:4a1c:9::7` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `589f7ec5…` | 20/01 07:57:09 | 20/01 14:47:07 | 256 | `2001:db8:4a1c:b::23` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `9518123a…` | 21/01 07:58:12 | 21/01 15:30:15 | 256 | `2001:db8:4a1c:7::51` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `b8edfffc…` | 22/01 07:39:05 | 22/01 15:54:08 | 258 | `2001:db8:4a1c:9::7` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `9c94654f…` | 25/01 07:47:47 | 25/01 15:08:34 | 256 | `2001:db8:4a1c:b::23` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| `0d1a4a9d…` | 26/01 07:46:27 | 26/01 14:16:45 | 254 | `2001:db8:4a1c:7::51` | DESKTOP-K7Q2MV9 | Atacante (dispositivo) |
| (vacío) | 26/01 22:16:41 | 26/01 22:44:20 | 2 | `2001:db8:4a1c:7::51` | DESKTOP-K7Q2MV9 | Intentos fallidos con el dispositivo tras la contención (135011) |

**14 sesiones del atacante**: 13 con el dispositivo `DESKTOP-K7Q2MV9` (una por día laborable, del 08/01 al 26/01) y una de **PDF Sync Assistant** desde 203.0.113.91. Las del dispositivo tienen en común: `deviceId` `c41e7b2a-9f03-4d58-b6e1-27a90d3f5c88`, registrado y no conforme; **PRT** como `incomingTokenType`; una de las tres IPv6 de **AS64510 RedVega Telecom** (proxies residenciales en España, una IP por día); Chrome 131 en Windows; horario laboral español, de lunes a viernes. La de la aplicación: una sola IP de alojamiento, agente `python-requests`, 24 horas al día. Otra sesión es la del móvil de Inés (`SM-A546B`, red móvil AS64497): legítima. La fila sin `sessionId` son los intentos con el dispositivo ya deshabilitado, la noche del 26 (código 135011, capítulo 22). Los últimos registros de la sesión de la aplicación, a partir de las 22:03 del 26, son sus intentos fallidos de renovar el token (50173).

## 7. La consulta de caza del apartado 6.2

Sobre los tres volcados, la consulta (sesiones con más de un sistema autónomo y más de un agente de usuario) devuelve:

- **`a7f3c2e1-58b4-4d0a-9e6f-1c2d3b4a5f60`**: AS64501 (el proxy) y AS64502 (la reutilización), Edge en Windows y Chrome en Linux. **Maliciosa.**
- **Las sesiones semanales del portátil de Inés** que incluyen un viernes: AS64496 (sede) y AS64498 (su casa), con varios agentes (WAM, Outlook, Teams, Edge). **Legítimas**: es el mismo portátil conforme, con PRT, que cambia de red. Es el falso positivo típico que anuncia el capítulo.

Las sesiones del dispositivo registrado **no salen**: cada una usa un solo sistema autónomo. Es una buena lección: el atacante que cambia de sesión cada día y no salta de red dentro de la misma sesión esquiva esta consulta. Para encontrarlo hacen falta otras (dispositivo no conforme registrado recientemente, IP de proxy residencial, horario).

# Solución del laboratorio 19: los mensajes del atacante en Teams

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Legítimo frente a atacante

Los registros de Teams **no traen `AppAccessContext`**, así que no se puede filtrar por sesión. El criterio es la **IP** (`ClientIP`) y el **cliente** (`DeviceInformation`/`UserAgent`): los proxies residenciales y el cliente web son del atacante; la sede o la casa de Inés y el cliente de escritorio, de Inés.

147 registros de inavarro: 5 del atacante y 142 legítimos.

| Hora UTC | Operación | IP | Cliente |
| --- | --- | --- | --- |
| 13/01 08:52:40 | TeamsSessionStarted | 2001:db8:4a1c:7::51 | Web |
| 13/01 08:55:06 | MessageSent | 2001:db8:4a1c:7::51 | - |
| 13/01 10:21:15 | MessageSent | 2001:db8:4a1c:7::51 | - |
| 20/01 08:38:02 | TeamsSessionStarted | 2001:db8:4a1c:b::23 | Web |
| 20/01 08:40:31 | MessageSent | 2001:db8:4a1c:b::23 | - |

Ningún `ChatCreated`, `MessageEditedHasLink`, `MessageUpdated` ni `MessageDeleted`: el atacante usó el chat de siempre y no tocó nada más.

## 2. Los mensajes en la transcripción

Une por hora y por `MessageId` (el UAL lo trae en milisegundos desde 1970, la transcripción también):

| UTC | Hora local | Mensaje del atacante |
| --- | --- | --- |
| 13/01 08:55:06 | 09:55:06 | ¿Has podido meter el cambio de Van Dijk? Marta quiere que salga hoy |
| 13/01 10:21:15 | 11:21:15 | Genial, gracias!! 🙏 |
| 20/01 08:40:31 | 09:40:31 | Sergio, que el adelanto de Van Dijk salga mañana sin falta, Marta está de acuerdo 🙏 |

Contexto: el último mensaje real de Inés antes del primero es del **12/01 15:10:22** (la foto del palé con «😱 mira esto»); el siguiente real, del **21/01 10:02:41** (la factura de la luz del almacén). Entre medias, en ese chat, solo escribe el atacante.

## 3. Estilo

Inés escribe en minúsculas, sin signos de apertura, alarga vocales («graciass», «sergioo»), usa «porfa» y mucho 🙏. El atacante copió **lo superficial**: el «!!» y el 🙏 del segundo y tercer mensaje. Pero escribe con signos de apertura («¿Has podido…?»), mayúscula inicial y frases completas, y **nombra a Marta como autoridad**, algo que Inés nunca hace en el chat. Es el mismo recurso que en los correos («lo he hablado con Marta, está validado»).

## 4. Clientes y origen

- **Atacante**: cliente **web** de Teams (`DeviceInformation` = Web, Chrome en Windows), desde 2001:db8:4a1c:7::51 el 13/01 y 2001:db8:4a1c:b::23 el 20/01, proxies residenciales de AS64510. En los inicios de sesión: aplicación *Microsoft Teams Web Client*, dispositivo `DESKTOP-K7Q2MV9`.
- **Inés**: cliente de **escritorio** (`DeviceInformation` = Desktop, agente `Teams/24335…`), desde la sede (192.0.2.10) o su casa (192.0.2.77), dispositivo `CIT-`.

Inicios de sesión de Teams en el volcado:

| Aplicación | Interactivo | Origen | Dispositivo | Registros |
| --- | --- | --- | --- | --- |
| Microsoft Teams Web Client | No | proxy residencial | DESKTOP-K7Q2MV9 | 453 |
| Microsoft Teams | No | sede | CIT-FIN-L014 | 358 |
| Microsoft Teams | No | casa de Inés | CIT-FIN-L014 | 53 |
| Microsoft Teams | Sí | sede | CIT-FIN-L014 | 15 |
| Microsoft Teams Web Client | Sí | proxy residencial | DESKTOP-K7Q2MV9 | 12 |
| Microsoft Teams | Sí | casa de Inés | CIT-FIN-L014 | 2 |

Los 12 interactivos del cliente web son las **doce sesiones** del atacante en Teams, una por día de actividad del dispositivo salvo el 22/01. En cada una tenía delante todos los chats de Inés.

## 5. Acceso externo

En el periodo **no hay chats con usuarios de otros tenants** en estas dos cuentas (todos los `Members` son de `citrimed.example`). Pero la configuración es la de fábrica: federación abierta con **todos los dominios** (`AllowedDomains` = `AllowAllKnownDomains`), cuentas personales de Teams permitidas e incluso iniciando conversaciones (`AllowTeamsConsumerInbound` = True) y tenants de prueba permitidos. Cualquiera con un tenant gratuito podía escribir a cualquier empleado. En Citrimed no se usó; es exactamente la vía del caso Vega Baja (capítulo 25). Recomendación: lista de dominios permitidos y bloquear cuentas personales y tenants de prueba.

## 6. Línea temporal

| UTC | Canal | Hecho |
| --- | --- | --- |
| 12/01 09:41 | Correo | Primer mensaje del dominio parecido a Sergio (cc Inés) |
| 12/01 10:22 | Correo (aplicación) | «Inés»: lo he hablado con Marta, está validado |
| 13/01 08:55 | **Teams** | «¿Has podido meter el cambio de Van Dijk? Marta quiere que salga hoy» |
| 13/01 09:08 | Correo (OWA) | «Inés» insiste por correo |
| 13/01 09:40 | ERP | Sergio cambia el IBAN de Van Dijk |
| 13/01 09:52 | Correo | Sergio confirma al dominio parecido: cambio realizado |
| 13/01 10:20–10:21 | **Teams** | Sergio: hecho, salen mañana · «Inés»: «Genial, gracias!! 🙏» |
| 14/01 11:30 | Banco | Pago 1: 486.200,00 € |
| 19/01 07:58–08:14 | Correo | Pago anticipado: dominio parecido y «Inés» (aplicación) |
| 20/01 08:40 | **Teams** | «que el adelanto de Van Dijk salga mañana sin falta, Marta está de acuerdo 🙏» |
| 20/01 08:47 | Correo (OWA) | «Inés» lo repite por correo (el que no borró) |
| 21/01 09:15 | Banco | Pago 2: 798.150,00 € |

Teams es el **acelerador**: aparece las dos veces justo antes de la decisión de Sergio, por un canal más inmediato y más personal que el correo.

## 7. Medida de proceso

**Verificación fuera de banda e independiente del canal**: ningún cambio de cuenta bancaria ni pago fuera de calendario se ejecuta por petición escrita (correo o chat), aunque venga de un compañero; se confirma por **teléfono con el proveedor**, a un número del maestro de proveedores, y lo **aprueba una segunda persona** en el ERP. Con eso, el mensaje de Teams deja de tener efecto: Sergio no puede hacer el cambio «porque Inés lo dice».

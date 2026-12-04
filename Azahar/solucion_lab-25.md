# Solución del laboratorio 25: caso final Vega Baja

*Forense Microsoft 365 y Entra ID a fondo* · Caso final · Material para quien ya ha entregado su informe.
Horas en UTC salvo que se indique otra cosa (hora peninsular: UTC+1 hasta el 28/03/2027 y UTC+2 desde entonces). Todos los datos son ficticios.

## Resumen del caso en diez líneas

1. **03/03 09:04**: un tenant externo («Microsoft Support», `soporte.microsoft@soportetecnico365.onmicrosoft.example`) escribe a Carmen por Teams y le pide que teclee el código `GQ7XN4KDL` en `microsoft.com/devicelogin`.
2. **03/03 09:12:40**: Carmen se autentica (con MFA) en la página auténtica de Microsoft. El atacante canjea el código desde `198.51.100.181` (AS64507, NL) con el cliente *Microsoft Authentication Broker*.
3. **03/03 09:14:05**: el atacante sincroniza seis carpetas del buzón de Carmen. Entre ellas está «Liquidaciones socios 2027», con las liquidaciones y los IBAN de los 340 socios. A las **09:31:02** registra el dispositivo `DESKTOP-4FJ8R2N` a nombre de Carmen y obtiene un PRT.
4. **04/03 08:55:17**: crea por REST la regla «Archivo», que mueve a `Archivo\2019` y marca como leído todo lo que llegue de `frischmarkt.example`.
5. **05/03 09:20:44**: desde el buzón real de Carmen anuncia a Katrin el «nuevo dominio de facturación» y borra el enviado. **08/03 10:12:33**: desde `vegabaja-coop.example` (203.0.113.180) envía la carta con el IBAN irlandés, en el mismo hilo.
6. **15/03, 29/03 y 09/04**: Frischmarkt paga 186.420,50 €, 241.880,00 € y 152.300,00 €, en total **580.600,50 €**. Los avisos de pago acaban en `Archivo\2019`.
7. **17/03**: desde la cuenta de Carmen, el atacante engaña a Iván por Teams con otro código de dispositivo. Crea en su buzón la regla «.» y el **30/03** responde a Katrin desde el buzón de Iván, confirmando el cambio de cuenta.
8. **18/03**: sube a OneDrive de Iván un PDF trampa y lo comparte con 26 compañeros. El PDF lleva a una página AiTM. Lucía da su contraseña, pero el MFA no se completa.
9. **22/03 03:10–03:40** (la sorpresa): una pulverización de contraseñas desde `203.0.113.171` contra las 125 cuentas de temporada acierta con `tmorales`, cuyo contrato terminó el 28/02. El atacante registra su propio Authenticator («iPhone 12») y descarga el directorio del personal de temporada.
10. **06/04**: amplía la regla de Carmen a Nordfrukt y Primeur Lyon y escribe a Nordfrukt, que no paga sin confirmación telefónica. El **13/04** el atacante sigue dentro: su última actividad en los volcados es de las 13:06.

---

## Fase 1. Preparación y preservación

### Pregunta 1. El encargo

**Cliente:** Cooperativa Hortofrutícola Vega Baja, representada por su gerente, Elena Sáez. **Contacto técnico:** Álvaro Pastor. **DPD:** Teresa Llorca.

Preguntas de la investigación:

1. ¿Cómo y cuándo obtuvo el atacante acceso a la cuenta de Carmen, y a qué otras cuentas accedió?
2. ¿Sigue dentro y por qué vías? ¿Qué hay que hacer para expulsarlo sin que vuelva?
3. ¿Cómo se comunicó el cambio de cuenta a Frischmarkt? ¿Se escribió a otros clientes?
4. ¿Qué datos leyó o se llevó? ¿Hay datos personales afectados y obligación de notificar?
5. ¿Cuánto dinero se desvió y en qué estado está cada pago?
6. ¿Qué controles fallaron y qué hay que cambiar?

Alcance: tenant `vegabaja.example` desde el 01/02/2027. Entregables: informe técnico, resumen ejecutivo, línea temporal y plan de contención. Se excluyen los sistemas locales del almacén y los equipos de Frischmarkt.

### Pregunta 2. Las dos acciones de preservación del martes por la mañana

1. **Exportar hoy los registros de inicio de sesión y de auditoría de Entra ID y configurar *diagnostic settings*** hacia un Log Analytics o una cuenta de almacenamiento. Con Entra ID P1 la retención es de 30 días. El 13/04 el registro más antiguo es del 14/03 (el primero de VB-01 es de las 09:42:12), así que cada día que pasa se pierde un día de evidencia. Lo ocurrido entre el 03/03 y el 13/03 ya no está en Entra ID.
2. **Poner en retención (*hold* de eDiscovery o *litigation hold*) los buzones de `cmolina` e `iferrer`, el OneDrive de `iferrer` y el sitio `Almacen`.** Los buzones tienen `RetainDeletedItemsFor = 30 días` (VB-05). El mensaje que el atacante borró el 05/03 ya se purgó el 04/04: hoy solo existe la copia que guarda Frischmarkt. Los borrados del 30/03 y del 06/04 caducan el **29/04** y el **06/05**.

También son urgentes estas otras fuentes, ordenadas por caducidad:

| Fuente | Retención | Caduca lo más antiguo |
| --- | --- | --- |
| Inicios de sesión y auditoría de Entra ID | 30 días | Ya caducado antes del 14/03 |
| Elementos recuperables | 30 días | 29/04 (borrado del 30/03) |
| Seguimiento de mensajes | 90 días | Hoy desde el 13/01 (el hilo de febrero caduca a finales de mayo) |
| Registro unificado de auditoría (Estándar) | 180 días | Agosto |

### Pregunta 3. Fuentes que faltan respecto a Azahar y sus consecuencias

| Falta en Vega Baja | Consecuencia |
| --- | --- |
| Inicios de sesión anteriores al 14/03 (retención de 30 días, sin exportación) | La IP y el dispositivo del canje del código de Carmen y todos sus accesos del 03/03 al 13/03 solo se conocen por el UAL |
| Registros de actividad de Graph (no hay *diagnostic settings*) | No se sabe qué llamadas a la API hizo el atacante: búsquedas, lectura de contactos o de la libreta de direcciones, enumeración de usuarios |
| Auditoría Premium (Business Premium tiene Estándar) | `Send` y `SearchQueryInitiated*` no se auditan. Los envíos se prueban con el seguimiento de mensajes y las búsquedas no se pueden reconstruir |
| Identity Protection (P2) | No hay detecciones de riesgo ni `riskyUsers`. En VB-01 el riesgo aparece como `hidden` |
| Defender for Cloud Apps y Sentinel | No hay correlación ni alertas de comportamiento |
| Ficheros originales (PDF) | Solo hay transcripciones y metadatos de VB-08 y VB-09 |

Para el apartado de limitaciones: la actividad del 03/03 al 13/03 en Entra ID, el detalle de las lecturas por `Sync` y cualquier acción vía Graph que no deje rastro en el UAL.

### Pregunta 4. Integridad

`sha256sum -c SHA256SUMS.txt` debe dar OK para todos los ficheros. Además, cada línea `SHA-256:` del MANIFIESTO debe coincidir con el hash del fichero. Anota en tu registro de acciones la hora de la comprobación y el resultado. En VB-08, `informe_exportacion.csv` lista los hashes de los elementos exportados con eDiscovery.

---

## Fase 2. La identidad

### Pregunta 5. El contacto por Teams

- **Fecha y hora:** miércoles 03/03/2027, primer mensaje a las **09:04:10 UTC** (10:04 peninsular). Coincide con el «miércoles por la mañana, sobre las diez» de Carmen.
- **Tenant:** `c7f1e2d4-3b5a-4e69-8f20-1a9d6c4b7e53` (`soportetecnico365.onmicrosoft.example`). Aparece en el chat de VB-08 y en el UAL (`ChatRetrieved` y `MessageSent` de Carmen con `ParticipantInfo.HasForeignTenantUsers = true` y el miembro con `TenantId` externo).
- **Cuenta y nombre visible:** `soporte.microsoft@soportetecnico365.onmicrosoft.example`, que se presentaba como **«Microsoft Support»**. Teams marca el chat como externo, pero el nombre visible lo elige el atacante.

### Pregunta 6. El primer acceso sin el registro de inicios de sesión

El inicio de sesión del 03/03 está fuera de VB-01, pero el primer acceso dejó rastro en otras fuentes:

| Hora (UTC) | Fuente | Qué muestra |
| --- | --- | --- |
| 09:12:40 | VB-04, `UserLoggedIn` (AzureActiveDirectoryStsLogon) | Carmen se autentica desde la sede (192.0.2.140) en la aplicación `29d9ed98-a469-4536-ade2-f981bc1d605e` (Microsoft Authentication Broker), con `RequestType = Cmsi:Cmsi`, la firma del flujo de código de dispositivo |
| 09:13:20 | VB-08 (chat) | «Hecho. Me ha salido que ya puedo cerrar la ventana» |
| **09:14:05–09:14:40** | VB-04, `MailItemsAccessed` de tipo `Sync` | **Primer acceso del atacante**, desde **198.51.100.181** (AS64507 NetEdge Hosting, Países Bajos), `ClientInfoString = Client=REST`, `AADSessionId = e289e8a7-cbed-af3c-db0f-05d4c0b0c6e8` |
| 09:31:02 | VB-04 (`Add device.`, `Add registered owner to device.`), VB-05 (`registrationDateTime`) | Registro de `DESKTOP-4FJ8R2N` (Workplace) |
| 10:40:23 | VB-04, `UserLoggedIn` | Primer uso del dispositivo desde la IP residencial 2001:db8:77aa:3::10 (AS64511) |

Fíjate en el detalle: la IP del `UserLoggedIn` es la de la víctima, porque es ella quien teclea el código. La del atacante aparece en lo que hace después con el token.

### Pregunta 7. El flujo de autenticación

Es **phishing con código de dispositivo** (*device code phishing*, el flujo OAuth 2.0 *device authorization grant*). El atacante pide un código para un cliente público de Microsoft (aquí, *Microsoft Authentication Broker*), se lo da a la víctima y espera. La víctima va a `microsoft.com/devicelogin`, que es la página auténtica, teclea el código y se autentica con su contraseña y su MFA. Microsoft entrega el token de acceso y el *refresh token* a quien pidió el código. Por eso Carmen tiene razón: no hubo página falsa ni proxy. El MFA se cumplió de verdad y la directiva VB01 aparece como `success`.

En los registros que se conservan, lo identifican estos campos:

- `authenticationProtocol = "deviceCode"` en el inicio de sesión interactivo de Iván del **17/03 a las 09:38:44**, el único de VB-01 con ese valor.
- `originalTransferMethod = "deviceCodeFlow"` en los inicios de sesión no interactivos que usan los tokens derivados: 15 de Iván y 4 de Carmen (16/03, 24/03, 01/04 y 08/04), todos desde 198.51.100.181.
- Un detalle que delata el robo: el inicio de sesión de Iván (sede) y los no interactivos desde 198.51.100.181 comparten `sessionId` (`107479a4-b228-51f2-30fc-1d456fe40920`).

El control que lo habría impedido es el de **flujos de autenticación** del acceso condicional (capítulo 8): bloquear el flujo de código de dispositivo para todos los usuarios, salvo excepciones justificadas.

### Pregunta 8. El dispositivo registrado

Sí: **`DESKTOP-4FJ8R2N`** (`deviceId f2a7c913-5d4e-4b80-9c1a-7e3b6d2f0a48`), con `trustType = Workplace` (registrado, no unido), no conforme y no administrado. Se registró el **03/03 a las 09:31:02**, 17 minutos después del primer acceso. Carmen solo usa `VB-PORT-CM01` y su iPhone (VB-10). El dispositivo aparece en:

- VB-05 `dispositivos.json` (`registrationDateTime`, `approximateLastSignInDateTime` el 13/04).
- VB-04 (`Add device.` y propietario registrado).
- VB-03 (`Update device` del 21/03 y del 04/04).
- VB-01 y VB-02: 84 inicios de sesión desde las IP residenciales con `deviceDetail.displayName = DESKTOP-4FJ8R2N` y token de tipo `primaryRefreshToken`.

**Consecuencia:** con el dispositivo registrado, el atacante tiene un **PRT**. Sobrevive al cambio de contraseña, cumple la exigencia de MFA de VB01 (el PRT lleva la notificación de MFA) y le permite pedir tokens nuevos para cualquier aplicación. Es la persistencia principal del caso. Hay que **eliminar o deshabilitar el dispositivo** además de revocar las sesiones (capítulo 10). Las IP residenciales cambian de `2001:db8:77aa:3::10` a `2001:db8:77aa:5::41` el 25/03, pero el dispositivo es el mismo.

### Pregunta 9. Métodos de autenticación

- **Carmen:** no. El Authenticator «iPhone 15» se registró el **22/03 a las 08:15:20**, desde la sede (192.0.2.140) y con su dispositivo conforme, tras un inicio de sesión con SMS a las 08:13. Carmen lo cuenta en la entrevista: cambió de móvil y Álvaro la ayudó. Es una **trampa**: un método nuevo en plena intrusión no es automáticamente del atacante. Al atacante no le hacía falta un método, porque tenía el PRT.
- **Iván:** no.
- **`tmorales`: sí.** Authenticator «iPhone 12», registrado el **22/03 a las 03:29:40** desde **203.0.113.171** (VB-03: `User started security info registration` a las 03:24:58 y `User registered security info`; VB-05 `metodos_autenticacion.json`). Ver la pregunta 24.

### Pregunta 10. Jorge Amorós en Marruecos

**Son legítimos.** VB-01 y VB-02 tienen 76 inicios de sesión desde Marruecos (2027-03-16 a 2027-04-09), en dos tramos: 16–19/03 y 05–09/04. Lo justifican estos atributos:

1. **Dispositivo:** `VB-PORT-JA04`, unido a Entra ID (`AzureAd`), `isCompliant = true`, `isManaged = true`. Es su portátil corporativo.
2. **Red:** `2001:db8:5500::/48`, AS64505 (operador móvil de Marruecos, Agadir). No es alojamiento ni proxy residencial español.
3. **Agente y aplicaciones:** Edge 134 en Windows, el portal de Office y las aplicaciones de escritorio (Microsoft Office y Teams), como en España. El atacante usa Chrome 133 o `python-requests`.
4. **Continuidad física:** último acceso desde España el 15/03 a las 06:10 (móvil, aeropuerto), vuelo a las 08:00 y primer acceso desde Agadir el 16/03. El viaje es posible y coincide con su relato (VB-10).
5. **Sesión y MFA:** tokens refrescados desde el mismo dispositivo con su PRT, sin interrupciones ni errores.

### Pregunta 11. FirmaPro

**No tiene relación.** Tiene `MailboxSettings.ReadWrite`, `Mail.ReadBasic.All` y `User.Read.All` como permisos de aplicación, pero:

- se concedieron el **10/06/2025**, por `adm-apastor`, casi dos años antes del incidente;
- el editor está verificado (`FirmaPro Digital S.L.`);
- `Mail.ReadBasic.All` no da acceso al cuerpo ni a los adjuntos;
- en VB-04 no hay **ningún** registro con su `AppId` (`fb0c6015-b9ae-7be5-8bb6-563b663ce83f`) en `AppAccessContext.ClientAppId` ni en `AppId`, entre el 01/02 y el 13/04. Las lecturas del atacante usan `d3590ed6-52b3-4102-aeff-aad2292ab01c` (Microsoft Office), `9199bf20-a13f-4107-85dc-02114787ef48` (OWA) y `29d9ed98-a469-4536-ade2-f981bc1d605e`.

Es una aplicación con privilegios que conviene revisar (¿necesita `Mail.ReadBasic.All`?), pero no es la vía de entrada. La política de consentimiento de usuario (VB-05) solo permite permisos de bajo riesgo de editores verificados. Por eso el atacante no usó una aplicación propia como en Azahar.

### Pregunta 12. Otras cuentas desde la infraestructura del atacante

| Cuenta | IP / ASN | Cuándo | Resultado |
| --- | --- | --- | --- |
| `cmolina` | 198.51.100.181 (AS64507) y 2001:db8:77aa:3::10 / 2001:db8:77aa:5::41 (AS64511) | 03/03–13/04 | **Éxito** (código de dispositivo, después PRT) |
| `iferrer` | 198.51.100.181 (AS64507) | 17/03–12/04, 15 no interactivos | **Éxito** (código de dispositivo, *refresh token*) |
| `lbenitez` | 203.0.113.160 (AS64503) | 18/03 09:01:12 y 09:03:40 | **Fallo 500121**: contraseña correcta, MFA sin completar. **La contraseña está comprometida** |
| `pmartinez` | 203.0.113.160 | 18/03 09:06:55 | Fallo 50126 (contraseña errónea) |
| `rgarcia` | 203.0.113.160 | 18/03 09:12:30 | Fallo 50126 |
| `tmorales` | 203.0.113.171 (AS64503) | 22/03, 24/03 y 02/04 | **Éxito** tras registrar su propio Authenticator |
| 107 cuentas F1 habilitadas | 203.0.113.171 | 22/03 03:10–03:40 | Fallo 50126 |
| 17 cuentas F1 deshabilitadas | 203.0.113.171 | 22/03 | Fallo 50057 |

Las IP 203.0.113.160 (página AiTM), 203.0.113.171 (pulverización) y 203.0.113.180 (servidor de correo de `vegabaja-coop.example`) están en el mismo sistema autónomo, AS64503. Ese es el enlace entre las tres campañas.

---

## Fase 3. El correo

### Pregunta 13. Reglas de buzón

| Buzón | Regla | Cuándo | Desde | Medio | Efecto |
| --- | --- | --- | --- | --- | --- |
| `cmolina` | «Archivo» | **04/03 08:55:17** (alta); **06/04 07:48:31** (modificación) | 2001:db8:77aa:3::10; 2001:db8:77aa:5::41 | **`UpdateInboxRules` con `Client=REST`** (registro de buzón, no cmdlet), con el PRT del dispositivo falso | Remitente contiene `frischmarkt.example` (desde el 06/04, también `nordfrukt.example` y `primeur-lyon.example`): mover a `Archivo\2019` y marcar como leído |
| `iferrer` | «.» | **17/03 10:05:12** | 198.51.100.181 | `New-InboxRule` desde OWA (`Client=OWA`) | Remitente contiene `frischmarkt.example` o `nordfrukt.example` **y** el cuerpo contiene IBAN, Konto, Kontoänderung o «bank details»: mover a `Fuentes RSS`, marcar como leído y detener el procesamiento |

La de Carmen **no aparece** si solo buscas `New-InboxRule` o `Set-InboxRule`. Hay que buscar también `UpdateInboxRules` (capítulo 14). Las reglas «Banco Levante», «Pedidos semanales», «Boletines» y «Productores Marruecos» de VB-05 son legítimas.

### Pregunta 14. Cómo llegó la carta a Frischmarkt

El hilo, reconstruido con `Message-ID`, `In-Reply-To` y `References` (VB-06, VB-08 y VB-09):

1. **25/02 08:31** Katrin → Carmen, «Rechnungen Februar / Facturas febrero». Legítimo.
2. **26/02 09:12** Carmen → Katrin, «RE: …». Legítimo, enviado desde la sede.
3. **05/03 09:20:44** «Carmen» → Katrin, «RE: …» (`<7495A58564ED9C841FF3D8A65CC32A6C@VB2PR04MBC140.eurprd04.prod.outlook.example>`). Lo envía el atacante desde el **buzón real**. Sale por Exchange Online y pasa SPF, DKIM y DMARC de `vegabaja.example` porque es el dominio legítimo. Anuncia que «la documentación de cobros llegará desde `carmen.molina@vegabaja-coop.example`». Katrin contesta a las 13:48 («We will wait for the letter») y la regla «Archivo» esconde la respuesta.
4. **08/03 10:12:33** `carmen.molina@vegabaja-coop.example` → Katrin, «RE: …» (`<94d42e7e9e9735fe46021f8e@mail.vegabaja-coop.example>`), con `In-Reply-To` el mensaje 3 y `References` todo el hilo. **Servidor de origen:** `mail.vegabaja-coop.example` [203.0.113.180], AS64503. **SPF pass, DKIM pass (d=vegabaja-coop.example) y DMARC pass (p=none)**: todo pasa porque se autentica el **dominio parecido**, no el de la cooperativa. Cliente: Thunderbird 128.7.1. Adjunto: `Carta_cambio_cuenta_VegaBaja.pdf`, creado el 07/03 a las 21:14 con Word, autor `cmolina`. El logotipo y la firma están copiados de documentos reales.

Este mensaje **no está** en el seguimiento de mensajes de Vega Baja: nunca pasó por su tenant. Solo se conoce por VB-09. El mensaje 3 da credibilidad al 4. Por eso Frischmarkt no desconfió del dominio nuevo.

### Pregunta 15. Envíos desde los buzones reales

| Fecha | Buzón | Destino | Asunto | Borrado | Fuentes |
| --- | --- | --- | --- | --- | --- |
| 05/03 09:20:44 | `cmolina` | Katrin (Frischmarkt) | RE: Rechnungen Februar / Facturas febrero | `MoveToDeletedItems` a las 09:21:30 y `SoftDelete` a las 09:21:52, desde 2001:db8:77aa:3::10 | VB-06 (seguimiento), VB-04 (borrado), VB-09 (copia de Frischmarkt). **El elemento ya se purgó** (30 días) |
| 30/03 08:14:27 | `iferrer` | Katrin | RE: Kontoänderung Vega Baja - bitte bestätigen | 08:15:02 / 08:15:24, desde 198.51.100.181 | VB-06, VB-04, VB-08 (`RecoverableItems_Deletions`) |
| 06/04 08:05:10 | `cmolina` | Lars Nyberg (Nordfrukt) | Actualización de datos de facturación / Updated billing details | 08:06:20 / 08:06:42, desde 2001:db8:77aa:5::41 | VB-06, VB-04, VB-08 |

Con Auditoría Estándar, **`Send` no se audita**. El envío lo demuestra el **seguimiento de mensajes**: remitente, destinatario, hora y `MessageId`. La autoría del atacante la dan los eventos `MoveToDeletedItems` y `SoftDelete` del UAL, segundos después, con la IP y el `AADSessionId` del atacante y el mismo `InternetMessageId`. El mensaje del 30/03 es grave: Frischmarkt tenía un control (confirmación por un segundo contacto) y el atacante lo anuló con el buzón de Iván, después de que la regla «.» escondiera la petición de Katrin.

### Pregunta 16. Otros clientes

- **Nordfrukt: sí.** El 06/04 a las 08:05 se le escribe desde el buzón de Carmen, preparando una segunda carta. Lars Nyberg responde el 07/04 a las 07:22 que retiene los pagos de abril y que **llamará para confirmar**. La regla «Archivo», ampliada la víspera, mueve la respuesta, y el atacante la lee a las 08:10. No hay pago desviado, pero hay que avisar a Nordfrukt hoy.
- **Primeur Lyon: no consta ningún mensaje del atacante** en el seguimiento: solo pedidos y facturas legítimos. Pero su dominio se añadió a la regla el 06/04: era el siguiente objetivo. También hay que avisarle.

### Pregunta 17. Qué leyó el atacante y con qué certeza

VB-04 tiene `MailItemsAccessed`, que Business Premium audita desde la ampliación de la auditoría estándar. Registra dos tipos de acceso:

- **`Sync`** (9 registros de Carmen y 4 de Iván, desde 198.51.100.181): sincronización de **carpetas enteras**. No dice qué mensajes, solo qué carpetas. **Certeza: hay que suponer leído todo lo que había en esas carpetas en ese momento.** El 03/03 eso incluye la Bandeja de entrada, Elementos enviados, **Liquidaciones socios 2027** (680 mensajes: las liquidaciones de diciembre y enero de los **340 socios**, sobre 1.020 a 13/04), Clientes\Frischmarkt, Clientes\Nordfrukt y Clientes\Primeur Lyon. Además, `Archivo\2019` el 16/03, el 24/03 y el 01/04. En el buzón de Iván, el 17/03: Bandeja de entrada, Elementos enviados, Clientes\Frischmarkt y Clientes\Nordfrukt.
- **`Bind`** (60 registros de Carmen con 286 mensajes identificados, y 10 de Iván con 26): mensajes concretos con su `InternetMessageId`. **Certeza alta.** Entre ellos están los tres *Zahlungsavis* de Frischmarkt, leídos entre 29 y 51 minutos después de llegar, la respuesta de Nordfrukt y la petición de confirmación de Katrin a Iván del 30/03.

Limitaciones: sin registros de Graph no se puede descartar lectura por la API fuera de lo auditado. Además, los accesos con el PRT a otras aplicaciones (Teams, OneDrive de Carmen) no tienen equivalente a `MailItemsAccessed`.

### Pregunta 18. Reenvíos

**No hay ninguno.** En VB-05: `ForwardingAddress` y `ForwardingSmtpAddress` vacíos en todos los buzones; ninguna regla con `ForwardTo` ni `RedirectTo`; directiva de correo no deseado saliente con `AutoForwardingMode = Off`; dominio remoto `*` con `AutoForwardEnabled = false`; la única regla de transporte añade el aviso [EXTERNO]. El atacante no lo necesitaba: leía el correo directamente con el PRT y escondía lo que no quería que se viera.

---

## Fase 4. La colaboración

### Pregunta 19. El documento de OneDrive

- **OneDrive de origen:** el de **Iván** (`/personal/iferrer_vegabaja_example/Documents`). Subido el **18/03 a las 08:47:03** desde 198.51.100.181 con el token robado (`FileUploaded`, ClientAppId Microsoft Office).
- **Tipo de enlace:** `SecureLinkCreated` a las 08:52:09 con `SharingLinkScope = SpecificPeople` y **26** `AddedToSecureLink` entre las 08:52:18 y las 08:52:43. Es un enlace para **personas específicas**, todas internas. No es anónimo y no lo bloquea ninguna directiva de uso compartido externo. Las notificaciones salen de `no-reply@sharepointonline.com` con el nombre de Iván, y pasan SPF, DKIM y DMARC.
- **Quién lo abrió** (`FileAccessed` y `FilePreviewed`): 9 personas: `lbenitez` (08:58), `pmartinez` (09:05), `rgarcia` (09:11), `rsanchez` (09:35), `adelgado` (09:42), `rmunoz` (09:49), `pgomez` (09:56), `mmorales` (10:03), `mortega` (10:10).

### Pregunta 20. Qué contenía

Un PDF de una página, sin tarifas. Solo tiene el texto «Este documento está protegido por Microsoft 365. Para ver el contenido, verifique su cuenta corporativa» y un botón **«Ver tarifas»** que enlaza a `https://tarifas-vegabaja.example/m365/auth?...`. Ese dominio resuelve a **203.0.113.160** (AS64503) y se registró el 16/03. Es una página **AiTM** que hacía de proxy del inicio de sesión de Microsoft: VB-01 tiene desde 203.0.113.160 los intentos de Lucía (500121: contraseña correcta, notificación sin responder porque la página no mostraba el número), de Pilar y de Rafael (50126). El PDF lo creó «Microsoft: Print To PDF» el 17/03 a las 21:58, sin autor. ZAP retiró las 26 notificaciones a las 11:05, cuando ya las habían abierto nueve personas.

### Pregunta 21. Descargas masivas

**No.** En VB-04 no hay ningún pico de `FileDownloaded` o `FileSyncDownloadedFull`. Las únicas descargas del periodo son las de `tmorales` en el sitio Almacen, cuatro en total:
- 2027-03-22 03:36:15 · FileDownloaded · Directorio_personal_temporada_2027.xlsx
- 2027-03-22 03:40:15 · FileDownloaded · Contactos_transportistas.xlsx
- 2027-03-24 10:17:47 · FileDownloaded · Directorio_personal_temporada_2027.xlsx
- 2027-03-24 10:21:47 · FileDownloaded · Contactos_transportistas.xlsx

Son pocas, pero `Directorio_personal_temporada_2027.xlsx` contiene datos personales de los trabajadores de temporada (pregunta 29).

### Pregunta 22. El papel del acceso externo de Teams

Fue la **puerta de entrada**. La configuración por defecto (`AllowFederatedUsers = true`, `AllowedDomains = AllowAllKnownDomains`, y además `ExternalAccessWithTrialTenants = Allowed`) dejó que un tenant recién creado, con el nombre visible «Microsoft Support», escribiera a Carmen sin que mediara nadie. Lo habría impedido cualquiera de estas medidas:

- Acceso externo solo para una **lista de dominios permitidos** (los clientes que usan Teams).
- **Bloquear los tenants de prueba** (`ExternalAccessWithTrialTenants = Blocked`), porque los atacantes suelen usar tenants nuevos o de prueba.
- Como mínimo, la advertencia de remitente externo (que Teams ya muestra) más formación específica.

El segundo engaño (Iván, 17/03) fue por un **chat interno** desde la cuenta de Carmen, así que ninguna configuración de acceso externo lo habría parado. Solo lo habría evitado bloquear el flujo de código de dispositivo.

---

## Fase 5. Detección, contención e informe

### Pregunta 23. Alertas

| Hora (UTC) | Alerta | Usuario | Destino |
| --- | --- | --- | --- |
| 17/03 10:19:40 | VB-ALERTA-01 Nueva regla de bandeja de entrada (directiva personalizada de Álvaro, solo `New-InboxRule`) | `iferrer` | `apastor@`, entregado a las 10:20:52 |
| 18/03 09:20:31 | Email reported by user as malware or phish (lo notificó Pilar Martínez) | `pmartinez` | `apastor@`, 09:21:44 |
| 18/03 11:05:00 | Email messages containing malicious URL removed after delivery (ZAP, 26 mensajes) | 26 usuarios | `apastor@`, 11:06:31 |

Las tres llegaron a un buzón **que existía**, a diferencia de Azahar, pero **nadie las miró**: los incidentes 41 y 42 siguen `active`, sin asignar y sin clasificar. **Ninguna** habría permitido cortar el ataque antes del primer pago (15/03): todas son posteriores. La regla de Carmen del 04/03 no disparó la alerta porque se creó con `UpdateInboxRules` y la directiva solo vigila `New-InboxRule`. La del 17/03 sí habría permitido evitar el **segundo y el tercer pago** (394.180,00 €) y el engaño a Nordfrukt. No hubo alerta de la pulverización del 22/03: sin Identity Protection, nadie la detecta.

### Pregunta 24. Consultas de caza

Carga VB-01, VB-02 y VB-04 en ADX o en Log Analytics (o úsalas con `jq` o PowerShell). Cuatro consultas, en KQL sobre tablas con los nombres de los campos del volcado:

```kql
// 1. Flujo de código de dispositivo, interactivo o heredado en los tokens
VB01_VB02
| where authenticationProtocol == "deviceCode" or originalTransferMethod == "deviceCodeFlow"
| summarize n=count(), ips=make_set(ipAddress), primera=min(createdDateTime), ultima=max(createdDateTime) by userPrincipalName, appDisplayName
```
Resultado: `iferrer` (sede + 198.51.100.181) y `cmolina` (198.51.100.181).

```kql
// 2. Pulverización: una IP, muchas cuentas, poco tiempo
VB01
| where status.errorCode in (50126, 50057, 50053, 50079)
| summarize cuentas=dcount(userPrincipalName), intentos=count() by ipAddress, bin(createdDateTime, 30m)
| where cuentas > 10
```
Resultado: **203.0.113.171, 22/03 entre las 03:00 y las 03:30 y entre las 03:30 y las 04:00, 125 cuentas** (107 con 50126, 17 con 50057 y 1 con **50079**: contraseña correcta y registro de MFA pendiente).

```kql
// 3. ¿Alguien entra con éxito después de su fecha de baja?
let bajas = VB05_usuarios | where isnotempty(employeeLeaveDateTime) | project userPrincipalName, baja=todatetime(employeeLeaveDateTime), accountEnabled;
VB01 | where status.errorCode == 0
| join kind=inner bajas on userPrincipalName
| where createdDateTime > baja
| project createdDateTime, userPrincipalName, ipAddress, appDisplayName, baja, accountEnabled
```
Resultado: **`tmorales`**, baja el 28/02 y cuenta habilitada, con inicios de sesión con éxito el 22/03 a las 03:31, el 24/03 a las 10:12 y el 02/04 a las 22:40, todos desde 203.0.113.171.

```kql
// 4. Misma sesión, distintas IP o ASN (robo de token)
VB01_VB02 | where isnotempty(sessionId)
| summarize ips=dcount(ipAddress), asns=make_set(autonomousSystemNumber) by sessionId, userPrincipalName
| where array_length(asns) > 1
```
Resultado: la sesión de Iván del 17/03 (AS64496 sede → AS64507). Variante sobre VB-04: todas las operaciones de regla (`New-InboxRule`, `Set-InboxRule`, `UpdateInboxRules`), que encuentran también la de Carmen.

**La sorpresa:** la consulta 2 o la 3 encuentran la intrusión en `tmorales`, que ninguna pregunta anterior pedía buscar. Sin MFA registrado, la directiva VB01 pidió registrarlo (50079) y el atacante registró su propio Authenticator (VB-03, 03:29:40). Después accedió al sitio Almacen y descargó `Directorio_personal_temporada_2027.xlsx` y `Contactos_transportistas.xlsx` el 22/03 y el 24/03. El actor parece el mismo (AS64503, igual que la página AiTM y el servidor del dominio parecido). Su objetivo probable era el reconocimiento: listas de personal y contactos de transportistas para nuevos fraudes.

### Pregunta 25. Plan de contención, en orden

El atacante tiene: **un PRT** ligado a un dispositivo registrado (Carmen), **refresh tokens** del flujo de código de dispositivo (Carmen e Iván, desde 198.51.100.181), **un método MFA propio** (`tmorales`), **una contraseña** robada (Lucía) y **reglas** en dos buzones. El orden importa, como recuerda Clara: si deshabilitas la cuenta y después la vuelves a habilitar sin haber quitado el dispositivo, el PRT revive.

0. **Antes de tocar nada:** exportación y *hold* (pregunta 2), coordinación con Elena y aviso a Frischmarkt, Nordfrukt y Primeur Lyon **por teléfono**, a números que ya constaran.
1. **Bloquear el inicio de sesión** de `cmolina`, `iferrer` y `tmorales` y **revocar todas las sesiones** (`Revoke-MgUserSignInSession`) de esas cuentas y de `lbenitez`.
2. **Deshabilitar y después eliminar el dispositivo `DESKTOP-4FJ8R2N`** (invalida el PRT). Revisar que no haya otros dispositivos `Workplace` no conformes registrados desde el 03/03.
3. **Eliminar el Authenticator «iPhone 12» de `tmorales`** y **deshabilitar la cuenta** de forma definitiva (baja del 28/02). Revisar el resto de bajas de temporada.
4. **Restablecer las contraseñas** de `cmolina`, `iferrer` y **`lbenitez`** (contraseña capturada el 18/03). Revisar los métodos de las tres cuentas.
5. **Eliminar las reglas** «Archivo» (Carmen) y «.» (Iván). Devolver a la bandeja de entrada los mensajes de `Archivo\2019` posteriores al 04/03 y los de `Fuentes RSS`.
6. **Acceso condicional:** directiva nueva que **bloquee el flujo de código de dispositivo** (condición de flujos de autenticación) para todos; exigir **MFA o dispositivo conforme para registrar o unir dispositivos** (acción de usuario), y limitar el registro de dispositivos.
7. **Teams:** acceso externo con lista de permitidos y tenants de prueba bloqueados.
8. **Correo:** bloquear `vegabaja-coop.example` y `tarifas-vegabaja.example` (lista de bloqueados de inquilinos) y comprobar que no quedan notificaciones del PDF. Eliminar el PDF del OneDrive de Iván (antes, preservado).
9. **Habilitar de nuevo** las cuentas de Carmen e Iván solo después de los pasos 2 a 6, y vigilar durante 30 días: inicios de sesión desde AS64503, AS64507 y AS64511, `deviceCode` y nuevas reglas.

### Pregunta 26. Línea temporal resumida y métricas

| Fecha y hora (UTC) | Actor | Hecho | Evidencia |
| --- | --- | --- | --- |
| 03/03 09:04:10 | Atacante | Primer mensaje por Teams desde `soporte.microsoft@soportetecnico365.onmicrosoft.example` | VB-08 chat; VB-04 `ChatRetrieved` |
| 03/03 09:12:40 | Carmen | Introduce el código y se autentica | VB-04 `UserLoggedIn` (Cmsi) |
| 03/03 09:14:05 | Atacante | `Sync` de seis carpetas desde 198.51.100.181 | VB-04 `MailItemsAccessed` |
| 03/03 09:31:02 | Atacante | Registra `DESKTOP-4FJ8R2N` | VB-04 `Add device.`; VB-05 |
| 04/03 08:55:17 | Atacante | Regla «Archivo» por REST | VB-04 `UpdateInboxRules` |
| 05/03 09:20:44 | Atacante | Correo a Katrin desde el buzón de Carmen; borrado a las 09:21 | VB-06; VB-04; VB-09 |
| 08/03 10:12:33 | Atacante | Carta desde `vegabaja-coop.example` | VB-09 |
| 15/03 | Frischmarkt | Pago 1: 186.420,50 € | VB-09; VB-06 (aviso) |
| 17/03 09:31–09:41 | Atacante / Iván | Engaño por Teams interno; código de dispositivo de Iván | VB-08; VB-01 `deviceCode` |
| 17/03 10:05:12 | Atacante | Regla «.» en el buzón de Iván | VB-04 `New-InboxRule`; VB-05 |
| 17/03 10:19:40 | Defender | Alerta VB-ALERTA-01 a `apastor@` (sin revisar) | VB-07; VB-06 |
| 18/03 08:47–08:52 | Atacante | PDF en el OneDrive de Iván compartido con 26 | VB-04 |
| 18/03 09:01–09:12 | Lucía, Pilar, Rafael | Intentos en la página AiTM | VB-01 |
| 22/03 03:10–03:40 | Atacante | Pulverización; `tmorales` comprometida, MFA propio a las 03:29:40 | VB-01; VB-03 |
| 22/03 08:15:20 | Carmen | Registro legítimo del iPhone 15 | VB-03; VB-10 |
| 24/03 10:12 | Atacante | `tmorales` descarga el directorio de temporada | VB-04 |
| 29/03 | Frischmarkt | Pago 2: 241.880,00 € | VB-09 |
| 30/03 07:55 → 08:14:27 | Katrin / Atacante | Katrin pide confirmación; el atacante confirma desde el buzón de Iván | VB-06; VB-08; VB-04 |
| 06/04 07:48–08:06 | Atacante | Regla ampliada y correo a Nordfrukt | VB-04; VB-06 |
| 09/04 | Frischmarkt | Pago 3: 152.300,00 € | VB-09 |
| 12/04 13:40:00 | Katrin | Pregunta por la «nueva cuenta en Irlanda» | VB-06; VB-09 |
| 13/04 13:06 | Atacante | Última actividad registrada (aún dentro) | VB-01/VB-02 |

Métricas (capítulo 23). Hay dos supuestos: la primera actividad es el primer acceso del 03/03 09:12:40, y la contención es el 13/04 a las 18:30 (hora a la que se termina el plan de la pregunta 25; ajústala a la tuya):

- **Permanencia:** del 03/03 09:12:40 al 13/04 18:30: **41 días, 9 h y 17 min**.
- **Tiempo hasta el impacto** (primer pago desviado, aviso de las 10:02 del 15/03): **12 días, 0 h y 49 min**.
- **Tiempo de detección:** primera señal de las herramientas el 17/03 10:19:40, **14 días, 1 h y 7 min** después del acceso. Primera persona que actuó: nadie en Vega Baja. El descubrimiento lo hizo un tercero (Katrin, 12/04 13:40), **40 días, 4 h y 27 min** después.
- **Tiempo de respuesta:** del descubrimiento (12/04 13:40) a la contención: **1 día, 4 h y 50 min**.

### Pregunta 27. Importe desviado y estado de cada pago

| Pago | Fecha | Importe | Estado según Frischmarkt (13/04) |
| --- | --- | --- | --- |
| FM-ZA-2027-0311 | 15/03/2027 | 186.420,50 € | Abonado; fondos sacados del 16/03 al 18/03. Recuperable: 0 |
| FM-ZA-2027-0388 | 29/03/2027 | 241.880,00 € | Abonado; fondos sacados el 30/03 y el 31/03. Recuperable: 0 |
| FM-ZA-2027-0472 | 09/04/2027 | 152.300,00 € | Cuenta bloqueada el 12/04; importe retenido; retrocesión pedida el 13/04 |
| **Total** | | **580.600,50 €** | Probable pérdida definitiva: **428.300,50 €** |

Cuenta beneficiaria: `IE64 FICT 9310 7712 4580 31` (BIC `FICTIE2DXXX`). Como en Azahar, quién soporta la pérdida es una cuestión jurídica: Frischmarkt pagó a una cuenta que no era la de la cooperativa, pero el engaño salió en parte del buzón real de Vega Baja. El informe debe describir los hechos sin pronunciarse sobre la responsabilidad.

### Pregunta 28. El informe

Estructura y contenido mínimo (capítulo 24):

- **Resumen ejecutivo** (una página, sin jerga): entre el 3 de marzo y el 13 de abril, una persona ajena a la cooperativa controló el correo de la responsable de tesorería y, desde el 17 de marzo, el del jefe de ventas de exportación. Con ese acceso convenció a Frischmarkt de que pagara a una cuenta irlandesa. Se desviaron 580.600,50 € en tres transferencias; la tercera (152.300,00 €) está retenida. El atacante intentó lo mismo con Nordfrukt, que no pagó. Además, entró en la cuenta de un trabajador de temporada dado de baja y se llevó el listado del personal de temporada. Leyó las liquidaciones de los 340 socios, con sus cuentas bancarias. A 13 de abril seguía dentro; el acceso se cortó esa tarde. Decisiones que se piden: aprobar los cambios de configuración, el procedimiento de verificación telefónica de cambios bancarios (también como aviso a los clientes), la revisión de bajas con RR. HH., la notificación a la AEPD y la comunicación a los socios.
- **Hallazgos**: preguntas 5 a 24, cada uno con su evidencia.
- **Alcance de los datos**: preguntas 17, 21 y 29.
- **Limitaciones**: pregunta 3, más la purga del elemento del 05/03.
- **Contención**: pregunta 25, con la hora real de cada acción.
- **Causas** (las puertas): pregunta 30.
- **Recomendaciones** con causa, responsable y plazo:

| Plazo | Recomendación | Corrige | Responsable |
| --- | --- | --- | --- |
| Inmediato | Contención de la pregunta 25 | Acceso actual | Faro / Álvaro |
| 7 días | Bloquear el flujo de código de dispositivo con acceso condicional | Puerta 2 | Álvaro |
| 7 días | Teams externo con lista de permitidos y tenants de prueba bloqueados | Puerta 1 | Álvaro |
| 7 días | MFA o dispositivo conforme para registrar dispositivos; dispositivo conforme para Tesorería y Ventas | Puerta 3 | Álvaro |
| 7 días | Procedimiento de bajas: RR. HH. comunica el fin de contrato el mismo día; deshabilitación automática por `employeeLeaveDateTime` | Puerta 7 | RR. HH. / Álvaro |
| 15 días | Directivas de alerta también para `UpdateInboxRules` y `Set-InboxRule`; buzón `seguridad@` con revisión diaria y suplente | Puerta 6 | Álvaro / Gerencia |
| 15 días | Carta a clientes: ningún cambio bancario es válido sin llamada a un número conocido | Puerta 5 | Tesorería / Gerencia |
| 30 días | *Diagnostic settings* a Log Analytics (inicios de sesión, auditoría, Graph) con 180 días de retención; retención de elementos eliminados con *hold* para Tesorería | Limitaciones | Álvaro |
| 90 días | Entra ID P2 para las cuentas de oficina, o un servicio gestionado de detección | Puerta 4 | Gerencia |
| 6 meses | Formación sobre códigos de dispositivo, falso soporte por Teams y enlaces de OneDrive | Puertas 1, 2 y 8 | Gerencia / Álvaro |

### Pregunta 29. ¿Notificar a la AEPD?

**Sí.** Es una brecha de confidencialidad de datos personales y no es improbable que entrañe un riesgo para los derechos y libertades de las personas (art. 33 RGPD). El plazo es de **72 horas** desde que Vega Baja tuvo conocimiento, el 13/04 por la mañana, así que vence el **16/04**. Datos afectados:

- **Socios (340 personas físicas):** las liquidaciones de diciembre y enero, sincronizadas el 03/03, con nombre, NIF, kilos, importes e **IBAN**. Además, lecturas `Bind` concretas en esa carpeta (66 mensajes identificados). Con el IBAN y el contexto, el riesgo de fraude (domiciliaciones o suplantación de la cooperativa ante los socios) es real. Por eso también conviene **comunicarlo a los socios** (art. 34), con recomendaciones.
- **Personal de temporada:** `Directorio_personal_temporada_2027.xlsx`, descargado dos veces por la cuenta `tmorales` (datos de contacto y, previsiblemente, identificación).
- **Contactos de clientes y transportistas:** datos de contacto profesionales, con riesgo menor, pero que se incluyen en la notificación.
- **Empleados:** correo interno de Tesorería y Ventas, con posibles nóminas o incidencias.

La DPD (Teresa Llorca) debe intervenir desde el primer día. Si la investigación sigue abierta, se puede notificar por fases.

### Pregunta 30. Las puertas de Vega Baja

| # | Momento | Control que habría cortado el ataque | Estado en Vega Baja | ¿Coincide con Azahar? |
| --- | --- | --- | --- | --- |
| 1 | 03/03 09:04 | Acceso externo de Teams restringido (lista de permitidos, sin tenants de prueba) | Abierto a todos | No (nueva) |
| 2 | 03/03 09:12 | Bloqueo del flujo de código de dispositivo en el acceso condicional | Sin directiva | No (nueva; la MFA resistente al phishing **no** lo habría evitado) |
| 3 | 03/03 09:31 | Dispositivo conforme o MFA para registrar dispositivos; dispositivo conforme para Tesorería | Solo para administradores (VB03) | **Sí** (puerta 2) |
| 4 | 03/03–17/03 | Respuesta al riesgo de Identity Protection | Sin P2, sin nadie mirando | **Sí** (puerta 3) |
| 5 | 08/03–15/03 y 30/03 | Verificación telefónica del cambio bancario | Confirmación por correo (y el atacante la contestó) | **Sí** (puerta 5) |
| 6 | 17/03 10:19 | Alertas con destino revisado | Llegaban a `apastor@`, que no las revisaba | **Sí** (puerta 6, con otro matiz: en Azahar no llegaban a nadie) |
| 7 | 22/03 03:21 | Deshabilitar las cuentas el día de la baja | `tmorales` habilitada 22 días después de su baja | No (nueva) |

Siete puertas, **cuatro coinciden** con las de Azahar (dispositivo conforme, riesgo, verificación bancaria y alertas). La puerta 4 de Azahar (consentimiento de aplicaciones) estaba **cerrada** en Vega Baja, así que el atacante la rodeó con una aplicación de primera parte de Microsoft. La puerta 7 de Azahar (help desk) no se usó. Ese es el aprendizaje: cerrar las puertas del último caso no basta, porque el atacante busca las que siguen abiertas.

---

## Checklist del docente

- [ ] Encuentra el primer acceso del 03/03 en el UAL (Sync desde 198.51.100.181) aunque VB-01 empiece el 14/03.
- [ ] Nombra `authenticationProtocol = deviceCode` y `originalTransferMethod = deviceCodeFlow`.
- [ ] Encuentra `DESKTOP-4FJ8R2N` y lo incluye en la contención **antes** de rehabilitar la cuenta.
- [ ] No atribuye al atacante el iPhone 15 de Carmen ni los accesos de Jorge desde Marruecos, ni culpa a FirmaPro.
- [ ] Encuentra la regla de Carmen con `UpdateInboxRules`, no solo la de Iván.
- [ ] Reconstruye el hilo hasta la carta y explica por qué DMARC pasa.
- [ ] Prueba los envíos sin `Send`: seguimiento de mensajes más borrados en el UAL.
- [ ] Distingue la certeza de `Sync` y de `Bind`.
- [ ] Encuentra la pulverización y `tmorales` (la sorpresa).
- [ ] Notifica a la AEPD por los IBAN de los socios y el directorio de temporada.

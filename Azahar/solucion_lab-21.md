# Solución del laboratorio 21: el barrido

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Carga y recuento

Crea la base de datos, ejecuta `crear_tablas.kql` y carga cada fichero. Después:

```kql
union withsource=Tabla SigninLogs, AADNonInteractiveUserSignInLogs, AuditLogs, MicrosoftGraphActivityLogs, UAL, MessageTrace, Devices, ServicePrincipals, OAuth2Grants, DominiosRDAP
| summarize Registros = count() by Tabla
```

Debe coincidir con `conteo_registros.txt`:

| Tabla | Registros |
| --- | --- |
| SigninLogs | 25.358 |
| AADNonInteractiveUserSignInLogs | 21.796 |
| AuditLogs | 2.271 |
| MicrosoftGraphActivityLogs | 44.919 |
| UAL | 21.153 |
| MessageTrace | 26.751 |
| Devices | 530 |
| ServicePrincipals | 93 |
| OAuth2Grants | 10 |
| DominiosRDAP | 18 |

## 2. Las diez consultas

Adaptaciones necesarias: en `ips_atacante` usa `let ips_atacante = dynamic([...])` con las siete IP del fichero; en la 3, la fecha de corte; en la 4, usa `UALx()` y `AuditData.Parameters`; en la 6, la red de la sede es solo 192.0.2.10; en la 7, la consulta del laboratorio 18 con umbral 50 descargas por usuario y hora.

| # | Consulta | Resultados | Interpretación |
| --- | --- | --- | --- |
| 1 | AiTM (sin dispositivo + otro AS en 2 h) | 2 | asoto (198.51.100.44 → 203.0.113.88); inavarro (198.51.100.44 → 203.0.113.88). Las dos tomas de cuenta conocidas: Inés el 07/01 y Andrea el 15/01. Ningún otro caso. |
| 2 | Fatiga de MFA | 1 | lgarcia 16/01 13:00 → 6 rechazos. **Hallazgo nuevo** (apartado 3). Los demás rechazos del periodo son aislados (11 usuarios, 1 cada uno). |
| 3 | Métodos desde IP nuevas | 20 | Tres del atacante: inavarro 07/01 09:02:44 desde 203.0.113.88; asoto 15/01 08:11:30 desde 203.0.113.88; nvera 18/01 16:53:44 desde 2001:db8:4a1c:9::7. Las otras 17 son altas legítimas desde el móvil o la sede el primer día que se usa esa IP; se revisan una a una y ninguna más es del atacante. |
| 4 | Reglas mínimas u ocultación | 3 | inavarro «..», inavarro «...», asoto «.». Las tres conocidas. Las reglas legítimas de Outlook de escritorio no tienen parámetros en el UAL (`UpdateInboxRules`). |
| 5 | Consentimientos de correo/ficheros | 3 | Los tres de PDF Sync Assistant (inavarro, asoto, nvera). El otro consentimiento del periodo, WeTransfer for Outlook (12/01 11:05:51), no pide correo ni ficheros. |
| 6 | Dispositivos fuera de la sede | 3 | De 7 registros de dispositivo en enero, 3 fuera de la sede: DESKTOP-K7Q2MV9 07/01 09:31:12 desde 203.0.113.88; iPhone 13 14/01 09:10:45 desde 2001:db8:5300:259::da; iPhone 15 14/01 13:53:43 desde 2001:db8:5200:154::ec. Solo `DESKTOP-K7Q2MV9` es del atacante; los dos iPhone son móviles nuevos de empleados registrados desde su red móvil (la consulta debería excluir el tipo de unión *Registered* de iOS/Android o comparar con el inventario). |
| 7 | Ráfagas de descarga | 2 | nvera 18/01 17:00 (1.412), nvera 18/01 18:00 (64). Solo la exfiltración de nvera. |
| 8 | Dominios parecidos | 9 | vandijk-koelvervoer.example (8), envases-ribera.example (1). El primero, conocido. **El segundo, `envases-ribera.example`, es nuevo** (apartado 4). |
| 9 | Envíos masivos internos | 1 | inavarro «Documentos de cierre del cuarto trimestre - revisión» 15/01 07:30 (38 destinatarios). El phishing interno; al cortar en franjas de 30 minutos queda en una o dos filas según el límite. |
| 10 | Contraseñas probadas desde IP del atacante | 5 | asoto [0, 50074, 50140, 50173], inavarro [0, 50074, 50140, 50173, 135011], lgarcia [50074, 500121], nvera [0, 50173], portuno [50074, 53000]. Con contraseña correcta: además de las tres cuentas comprometidas, **portuno** y **lgarcia**. Con contraseña incorrecta (solo 50126): mhernandez. |

## 3. La fatiga de MFA

- **Contra**: Lorena García (`lgarcia`, comercial).
- **Cuándo**: 16/01 de 13:02:08 a 13:08:53 UTC, 6 intentos.
- **Desde**: `2001:db8:4a1c:b::23` (AS64510, proxy residencial del atacante), aplicación OfficeHome, Chrome en Windows.
- **Resultado**: contraseña correcta en todos (paso primario `Correct password`) y **6 rechazos** de la notificación (500121, `MFA denied; user declined the authentication`). Ningún éxito. La contraseña se había capturado el 15/01 en el proxy AiTM (50074 + 500121 aquel día). Lorena rechazó las seis notificaciones y no lo comunicó.

```kql
SigninLogs | where UserPrincipalName == "lgarcia@citrimed.example" and TimeGenerated between (datetime(2027-01-15) .. datetime(2027-01-17))
| project TimeGenerated, IPAddress, AppDisplayName, ResultType, Paso2 = tostring(AuthenticationDetails[1].authenticationStepResultDetail)
```

## 4. El segundo dominio parecido

- **Correo**: 25/01 09:12:07 UTC, de `administracion@envases-ribera.example` a `sparedes@citrimed.example`, asunto «Cambio de entidad bancaria – Envases Ribera S.L.», desde **203.0.113.120**: la **misma IP** que el dominio parecido de Van Dijk (AS64503, CloudRapid).
- **Registro** (`DominiosRDAP`): **21/01/2027 16:07:33 UTC**, mismo registrador y mismos servidores DNS que `vandijk-koelvervoer.example`. El mismo día del segundo pago a Van Dijk (09:15): el atacante preparaba el siguiente fraude con otro proveedor que había encontrado en el correo de Andrea y de Inés.
- **Estado**: no procesado. Sergio no respondió (no hay mensaje saliente al dominio).

## 5. Consulta propia: envío masivo seguido de borrado masivo

```kql
let envios = UALx() | where Operation == "Send"
| summarize Envios = count(), Ini = min(CreationDate), Fin = max(CreationDate) by UserId, Franja = bin(CreationDate, 30m)
| where Envios >= 20;
let borrados = UALx() | where Operation in ("MoveToDeletedItems", "SoftDelete", "HardDelete")
| extend Carpeta = tostring(AuditData.AffectedItems[0].ParentFolder.Path)
| where Carpeta has "Sent Items" or Carpeta has "Deleted Items"
| summarize Borrados = count(), IniB = min(CreationDate) by UserId, FranjaB = bin(CreationDate, 30m);
envios | join kind=inner borrados on UserId
| where IniB between (Ini .. (Fin + 1h)) and Borrados >= Envios
| project UserId, Ini, Fin, Envios, IniB, Borrados
```

Resultado: una fila, inavarro, 15/01: 38 `Send` entre 07:40 y 07:51 y 76 borrados (38 `MoveToDeletedItems` + 38 `SoftDelete`) entre 07:52 y 07:53.

## 6. Consulta propia: delegado desde una IP nueva

```kql
let propias = UALx() | where Operation == "MailItemsAccessed" and toint(AuditData.LogonType) == 0
| where tostring(AuditData.MailboxOwnerUPN) =~ UserId
| summarize by UserId, IP;
UALx() | where Operation == "MailItemsAccessed" and toint(AuditData.LogonType) == 2
| join kind=leftanti propias on UserId, IP
| summarize Registros = count(), Ini = min(CreationDate), Fin = max(CreationDate) by UserId, Buzon = tostring(AuditData.MailboxOwnerUPN), IP
```

Resultado: inavarro sobre mrobles el 11/01 desde `2001:db8:4a1c:7::51` (167 registros, 10:14–10:51). Matiz: el atacante sí había accedido al buzón de Inés desde esa IP antes, así que si construyes `propias` con todos los registros de inavarro, la IP **no** es nueva. Construye la línea base con un periodo anterior al compromiso (diciembre) o solo con sesiones de dispositivos conformes.

## 7. Tres reglas de detección

| Regla | Frecuencia y ventana | Umbral | Destinatario | Falsos positivos esperados |
| --- | --- | --- | --- | --- |
| Fatiga de MFA (consulta 2) | Cada 15 min sobre los últimos 60 min | ≥ 3 rechazos 500121 del mismo usuario | seguridad@ y guardia de SoporteNet; respuesta: llamar al usuario y cambiar su contraseña | Bajos: en enero, 11 rechazos aislados en todo el tenant |
| Consentimiento de usuario con correo o ficheros (consulta 5) | Cada hora sobre la última hora | 1 evento | seguridad@; revisar la aplicación antes de 24 h | Casi nulos si se cambia la directiva de consentimiento (laboratorio 11); si no, aplicaciones legítimas nuevas |
| Envío masivo + borrado masivo (apartado 5) | Cada 30 min sobre las últimas 2 h | ≥ 20 envíos y ≥ 20 borrados de Enviados | seguridad@ con severidad alta; bloquear la cuenta | Casi nulos: un envío masivo legítimo no se borra de Elementos enviados |

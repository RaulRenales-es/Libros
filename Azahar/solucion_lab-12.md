# Solución del laboratorio 12: lo que hizo la aplicación

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


Las peticiones se atribuyen a cada cuenta por `UserId`: inavarro `fc733c6b-77ac-893e-e61c-0fbeee766401`, asoto `f4173d66-c662-6b48-bf59-9a5c9fba7991`, nvera `454e96b5-8d58-4d4e-a575-79cba0c2e04b`.

## 1. Resumen por usuario, método y código

41.207 peticiones en total.

```kql
GraphAct | summarize n=count() by UserId, RequestMethod, ResponseStatusCode | order by UserId, RequestMethod
```

| Usuario | Método | Código | Peticiones |
| --- | --- | --- | --- |
| asoto | GET | 200 | 11.391 |
| inavarro | DELETE | 204 | 80 |
| inavarro | GET | 200 | 21.446 |
| inavarro | POST | 202 | 40 |
| nvera | GET | 200 | 8.186 |
| nvera | GET | 302 | 64 |

Los `302` son las descargas de ficheros de SharePoint (`/content` redirige a la URL de descarga, y la aplicación pide después el elemento). No hay ni un `403` ni un `429`: la aplicación tenía todos los permisos que necesitaba y no forzó el ritmo hasta el punto de ser limitada.

## 2. Términos de búsqueda

```kql
GraphAct | extend q = coalesce(extract(@'\$search="([^"]+)"', 1, url_decode(RequestUri)), extract(@"search\(q='([^']+)'\)", 1, url_decode(RequestUri)))
| where isnotempty(q) | summarize primera=min(TimeGenerated) by UserId, q | order by primera asc
```

| Primera vez (UTC) | Usuario | Término | Dónde |
| --- | --- | --- | --- |
| 07/01 09:19:12 | inavarro | `IBAN` | correo |
| 07/01 09:21:40 | inavarro | `Van Dijk` | correo |
| 07/01 09:24:03 | inavarro | `transferencia` | correo |
| 07/01 09:30:51 | inavarro | `remesa` | correo |
| 08/01 03:12:20 | inavarro | `bankgegevens` | correo |
| 08/01 03:15:02 | inavarro | `SWIFT` | correo |
| 09/01 02:41:37 | inavarro | `pago proveedores` | correo |
| 09/01 02:44:15 | inavarro | `certificado titularidad` | correo |
| 10/01 04:02:09 | inavarro | `firma Marta` | correo |
| 10/01 04:05:33 | inavarro | `sello` | correo |
| 15/01 08:31:22 | asoto | `pedido` | correo |
| 15/01 08:33:47 | asoto | `factura` | correo |
| 15/01 08:36:10 | asoto | `Van Dijk` | correo |
| 16/01 02:20:31 | asoto | `transporte` | correo |
| 16/01 02:24:58 | asoto | `Alemania` | correo |
| 18/01 18:05:40 | nvera | `nóminas` | correo |
| 18/01 18:06:12 | nvera | `IBAN` | correo |
| 18/01 18:07:01 | nvera | `banco` | correo |
| 18/01 18:08:15 | nvera | `contrato` | correo |
| 18/01 18:09:02 | nvera | `confidencial` | correo |
| 18/01 18:09:30 | nvera | `nóminas` | OneDrive |
| 18/01 18:09:36 | nvera | `nóminas` | SharePoint Finanzas |
| 18/01 18:09:50 | nvera | `IBAN` | OneDrive |
| 18/01 18:09:56 | nvera | `IBAN` | SharePoint Finanzas |
| 18/01 18:10:10 | nvera | `banco` | OneDrive |
| 18/01 18:10:16 | nvera | `banco` | SharePoint Finanzas |
| 18/01 18:10:30 | nvera | `contrato` | OneDrive |
| 18/01 18:10:36 | nvera | `contrato` | SharePoint Finanzas |
| 18/01 18:10:50 | nvera | `confidencial` | OneDrive |
| 18/01 18:10:56 | nvera | `confidencial` | SharePoint Finanzas |

- **Inés (07–10/01)**: primero el dinero (`IBAN`, `transferencia`, `remesa`) y el proveedor (`Van Dijk`, y en neerlandés `bankgegevens`); luego lo necesario para falsificar: `certificado titularidad`, `firma Marta`, `sello`. Las dos últimas, el 10/01, un día antes del registro del dominio parecido. Fíjate en las horas: las de los días 8, 9 y 10 son de madrugada, cuando nadie mira.
- **Andrea (15–16/01)**: `pedido`, `factura`, `Van Dijk`, `transporte`, `Alemania`. Buscaba **otros proveedores** con los que repetir la estafa.
- **Nicolás (18/01)**: `nóminas`, `IBAN`, `banco`, `contrato`, `confidencial`, en el correo y en OneDrive y el sitio de Finanzas. Es la fase de **exfiltración de datos** para extorsión o venta.

## 3. Peticiones de escritura

120 peticiones de escritura: 40 `POST`, 80 `DELETE` y ningún `PATCH`.

| Hora UTC | Usuario | Petición | Código | Correo en el seguimiento |
| --- | --- | --- | --- | --- |
| 12/01 10:22:40 | inavarro | `POST /me/sendMail` | 202 | 12/01 10:22:42 inavarro → sparedes, «RE: Facturas pendientes diciembre – actualización de datos bancarios», FromIP 203.0.113.91 |
| 12/01 10:22:52 y 10:23:05 | inavarro | 2 × `DELETE /me/messages/{id}` | 204 | - |
| 15/01 07:40:03–07:51:48 | inavarro | 38 × `POST /me/sendMail` | 202 | 38 mensajes «Documentos de cierre del cuarto trimestre - revisión» a 38 compañeros, de 07:40:04 a 07:51:49, FromIP 203.0.113.91 |
| 15/01 07:52:30–07:53:41 | inavarro | 76 × `DELETE /me/messages/{id}` | 204 | - |
| 19/01 08:14:11 | inavarro | `POST /me/messages/{id}/reply` | 202 | Fuera del volcado (12–15/01). En el seguimiento completo del laboratorio 16: 19/01 08:14:13 inavarro → sparedes, «RE: Pago anticipado facturas enero – cierre de ejercicio» |
| 19/01 08:14:26 y 08:14:39 | inavarro | 2 × `DELETE /me/messages/{id}` | 204 | - |

Un detalle: el seguimiento registra cada mensaje uno o dos segundos después del `POST`, y con `FromIP` = 203.0.113.91, el servidor de la aplicación. Es la forma de reconocer en el seguimiento un envío hecho por Graph y no desde Outlook.

## 4. Del envío al borrado

- 12/01: 12 s del envío al primer `DELETE` y 13 s más hasta el segundo.
- 15/01: el último envío es a las 07:51:48 y el primer borrado a las 07:52:30; los 76 borrados duran 71 s.
- 19/01: 15 s y 13 s.

Siempre **dos `DELETE` por envío**, con identificadores distintos: el primero borra el mensaje de **Elementos enviados** (que, al borrarse, pasa a Elementos eliminados con un identificador nuevo) y el segundo lo borra de **Elementos eliminados**. Resultado: el mensaje queda en Elementos recuperables, invisible para Inés, pero recuperable (laboratorio 17). La tabla del apartado 12.3 omite los dos borrados del 19/01 en su tabla; en los datos están.

## 5. Peticiones e inicios de sesión

```kql
GraphAct | join kind=leftouter (NI | project SignInActivityId=UniqueTokenIdentifier, TokenIP=IPAddress) on SignInActivityId
| summarize count() by IPAddress, TokenIP
```

41.207 de 41.207 peticiones (100 %) se unen con un inicio de sesión no interactivo. Los tokens se obtuvieron desde: 203.0.113.91 (41.207). Las peticiones salen de: 203.0.113.91 (41.207). **Coinciden**: la misma máquina de Nordhost (AS64502, Frankfurt) renueva el token y lo usa. No hay robo de token de la aplicación; el atacante opera su propio servidor.

## 6. Volumen descargado

Suma de `ResponseSizeBytes` de los `GET` (incluye los `200` de los ficheros de SharePoint; los `302` miden 0):

| Usuario | GB |
| --- | --- |
| inavarro | 1,15 |
| asoto | 0,39 |
| nvera | 0,33 |
| **Total** | **1,86** |

Los cinco días-usuario de más volumen: inavarro 14/01 69,6 MB; inavarro 23/01 69,3 MB; inavarro 19/01 68,7 MB; inavarro 15/01 68,2 MB; inavarro 13/01 67,6 MB. Es una **estimación**: `ResponseSizeBytes` mide la respuesta HTTP (JSON con el cuerpo y los adjuntos en base64, que ocupan un tercio más) y cuenta varias veces lo que se pidió varias veces. Para la notificación de datos personales importa qué mensajes, no cuántos bytes (laboratorio 15).

## 7. Patrón horario

La aplicación reparte su actividad las 24 horas: el 40 % de las peticiones son entre las 20:00 y las 06:00 UTC, con un mínimo de 1.601 y un máximo de 1.886 peticiones por hora. La muestra legítima se concentra en el horario de oficina: solo el 3 % fuera de él, con el pico entre las 10:00 y las 11:00 UTC. Además, la muestra legítima usa `ClientAuthMethod` = 0 (cliente público: Office, Teams), y PDF Sync usa 1 (cliente confidencial con secreto), con `python-requests` como agente.

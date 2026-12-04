# Solución del laboratorio 16: el dominio parecido

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. La conversación

```kql
MT | where SenderAddress has "vandijk-koelvervoer.example" or RecipientAddress has "vandijk-koelvervoer.example"
     or (SenderAddress startswith "inavarro" and (Subject has "actualización de datos bancarios" or Subject has "Pago anticipado"))
| order by Received asc
```

| Hora UTC | De | Para | Asunto | FromIP / ToIP |
| --- | --- | --- | --- | --- |
| 12/01 09:41:33 | j.devries@vandijk-koelvervoer.example | sparedes@citrimed.example | RE: Facturas pendientes diciembre – actualización de datos bancarios | 203.0.113.120 |
| 12/01 09:41:33 | j.devries@vandijk-koelvervoer.example | inavarro@citrimed.example | RE: Facturas pendientes diciembre – actualización de datos bancarios | 203.0.113.120 |
| 12/01 10:05:12 | sparedes@citrimed.example | j.devries@vandijk-koelvervoer.example | RE: Facturas pendientes diciembre – actualización de datos bancarios | 203.0.113.120 |
| 12/01 10:22:42 | inavarro@citrimed.example | sparedes@citrimed.example | RE: Facturas pendientes diciembre – actualización de datos bancarios | 203.0.113.91 |
| 12/01 11:02:47 | j.devries@vandijk-koelvervoer.example | sparedes@citrimed.example | RE: Facturas pendientes diciembre – actualización de datos bancarios | 203.0.113.120 |
| 13/01 09:08:45 | inavarro@citrimed.example | sparedes@citrimed.example | RE: Facturas pendientes diciembre – actualización de datos bancarios | 2001:db8:4a1c:7::51 |
| 13/01 09:52:20 | sparedes@citrimed.example | j.devries@vandijk-koelvervoer.example | RE: Facturas pendientes diciembre – actualización de datos bancarios | 203.0.113.120 |
| 15/01 10:30:05 | j.devries@vandijk-koelvervoer.example | sparedes@citrimed.example | RE: Facturas pendientes diciembre – actualización de datos bancarios | 203.0.113.120 |
| 19/01 07:58:41 | j.devries@vandijk-koelvervoer.example | sparedes@citrimed.example | Pago anticipado facturas enero – cierre de ejercicio | 203.0.113.120 |
| 19/01 07:58:41 | j.devries@vandijk-koelvervoer.example | inavarro@citrimed.example | Pago anticipado facturas enero – cierre de ejercicio | 203.0.113.120 |
| 19/01 08:14:13 | inavarro@citrimed.example | sparedes@citrimed.example | RE: Pago anticipado facturas enero – cierre de ejercicio | 203.0.113.91 |
| 19/01 09:40:30 | sparedes@citrimed.example | j.devries@vandijk-koelvervoer.example | RE: Pago anticipado facturas enero – cierre de ejercicio | 203.0.113.120 |
| 20/01 08:31:55 | j.devries@vandijk-koelvervoer.example | sparedes@citrimed.example | RE: Pago anticipado facturas enero – cierre de ejercicio | 203.0.113.120 |
| 20/01 08:47:20 | inavarro@citrimed.example | sparedes@citrimed.example | RE: Pago anticipado facturas enero – cierre de ejercicio | 2001:db8:4a1c:b::23 |
| 21/01 09:20:14 | sparedes@citrimed.example | j.devries@vandijk-koelvervoer.example | RE: Pago anticipado facturas enero – cierre de ejercicio | 203.0.113.120 |
| 21/01 12:03:39 | j.devries@vandijk-koelvervoer.example | sparedes@citrimed.example | RE: Pago anticipado facturas enero – cierre de ejercicio | 203.0.113.120 |

Los entrantes con copia a Inés aparecen dos veces (una por destinatario). En sentido de negocio: el atacante escribe como Joost desde el dominio parecido, Sergio pide confirmación, «Inés» (la aplicación, desde 203.0.113.91) le dice que Marta lo ha validado, y Sergio cambia la cuenta y paga dos veces (13/01 y 21/01). Además del hilo de la sección 16.3 aparecen dos mensajes de «Inés» a Sergio que no salieron de la aplicación sino de Outlook en la web con el dispositivo registrado: 13/01 09:08:45 y 20/01 08:47:20, desde los proxies residenciales (laboratorio 13). Los internos por la aplicación se reconocen por `FromIP` 203.0.113.91.

## 2. Cabeceras del 12/01 (fichero 03)

- **Saltos**: tres `Received` (de abajo arriba): `mail.vandijk-koelvervoer.example` (203.0.113.120) → EOP (Frontend Transport) → servidor de buzones de Citrimed. Un solo salto externo: el atacante envía directamente desde su VPS.
- **IP de origen**: 203.0.113.120, PTR `vps-120.cloudrapid.example`, AS64503 CloudRapid (FR).
- **SPF** `pass` (la IP está en el SPF del dominio parecido), **DKIM** `pass` (`header.d=vandijk-koelvervoer.example`), **DMARC** `pass`, **compauth** `pass` reason 100.
- **SCL** 1, `SFV:NSPM`, `CAT:NONE`: ningún filtro lo marcó.
- **Veredicto**: un correo **auténtico de un dominio que no es el de Van Dijk**. La autenticación dice que el remitente es quien dice ser *para ese dominio*; no dice nada de si el dominio es el que esperas.

## 3. Frente al mensaje auténtico de Joost (fichero 01)

Además del dominio (`vandijkkoelvervoer.example` frente a `vandijk-koelvervoer.example`):

- IP y red: 198.51.100.70 con PTR `mail.vandijkkoelvervoer.example` frente a un VPS francés.
- DKIM: el real firma con `selector1` publicado como CNAME hacia su tenant de Microsoft 365; el falso, con una clave propia.
- El real **no lleva `X-Mailer`** (sale de Exchange Online); el falso lleva `X-Mailer: Microsoft Outlook 16.0`, un Outlook de escritorio conectado a un servidor SMTP propio.
- `Content-Language`: los dos `nl-NL`; el atacante cuidó el detalle.
- DNS: el real tiene DMARC `p=quarantine` y DNSSEC; el falso, `p=none` y sin DNSSEC.

## 4. Cómo se coló en el hilo

Con **`In-Reply-To: <3C8A912A92DE1B00FBB8@EUR03PR03BMB7571.prod.outlook.example>`** y **`References`** con los cuatro `Message-ID` del hilo real «Facturas pendientes diciembre» (<3db30735eb6e8f0f9d6ad705@mail.vandijkkoelvervoer.example>, <602204C9D352A3511211@EUR03PR08DMB8870.prod.outlook.example>, <b6ffbdcffc30880360109c11@mail.vandijkkoelvervoer.example>, <3C8A912A92DE1B00FBB8@EUR03PR03BMB7571.prod.outlook.example>), más `Thread-Topic: Facturas pendientes diciembre` y un `Thread-Index` coherente. Outlook agrupa conversaciones por esas cabeceras y por el asunto: el mensaje aparece **dentro** del hilo de nueve años. El atacante sacó los identificadores del buzón de Marta el 11/01 (laboratorio 15). `Reply-To` no hace falta: el dominio entero es suyo.

## 5. El mensaje de Envases Ribera (fichero 02)

Pasa SPF, DKIM, DMARC y compauth, SCL 1, porque **es un mensaje legítimo de una cuenta comprometida**: salió de 198.51.100.160, el servidor de correo real de Envases Ribera, firmado con su DKIM. Ningún control de autenticación puede detectarlo. Lo malicioso está en el contenido: un enlace que parece de SharePoint y redirige al proxy AiTM. Es el típico eslabón de una cadena de BEC: el atacante compromete a un proveedor y lo usa para llegar al siguiente.

## 6. El registro del dominio

RDAP: **11/01/2027 a las 14:52:08 UTC**, registrador RegistroRápido Ltd., titular oculto, servidores DNS de CloudRapid (el mismo proveedor que el VPS de envío). En la cronología:

- 10/01 04:02–04:05: la aplicación busca `firma Marta` y `sello` en el correo de Inés.
- 11/01 10:14–10:51: lectura delegada del buzón de Marta, incluida la carpeta Van Dijk.
- **11/01 14:52: registro del dominio**, cuatro horas después.
- 12/01 09:41: primer mensaje del dominio parecido.

El atacante necesitó menos de un día entre conocer la conversación y explotarla.

## 7. El phishing interno

38 mensajes «Documentos de cierre del cuarto trimestre - revisión», de 15/01 07:40:04 a 15/01 07:51:49, todos desde **FromIP 203.0.113.91** (el servidor de PDF Sync, no un cliente de Citrimed), a 38 personas: asoto, portuno, lgarcia, mhernandez, mrobles, sparedes, bcampillo, jortiz, rmartinez, dsanchez, efuster, truiz, amoreno, bmartinez, nmolina, eespinosa, acanovasm, asanchez, smolina, amarin, afusterg, azapata, respinosam, msanchez, jmateo, scampillo, svalero, jhernandez, pmoreno, florente, bsoler, avalero, gmarin, pgarcia, mhernandezp, degea, lgomez, vsanchez. El fichero 05 lo confirma: `X-MS-Exchange-Organization-SubmissionSource: REST` y el `ClientAppId` de la aplicación.

## 8. Medidas

1. **Protección contra suplantación de dominios y usuarios** (Defender para Office 365, directiva antiphishing) con los dominios de los proveedores clave como dominios protegidos: `vandijk-koelvervoer.example` habría saltado como dominio parecido.
2. **Etiqueta de remitente externo** (`Set-ExternalInOutlook -Enabled $true`) y aviso de *primer contacto*: Sergio habría visto «Externo» y «no suele recibir correo de esta dirección» en un hilo supuestamente antiguo.
3. **Alertas de dominios recién registrados** en la pasarela o en Defender (reputación por antigüedad), y bloqueo o cuarentena de dominios de menos de 30 días que imitan a contactos existentes.
4. **De proceso**: cualquier cambio de cuenta bancaria de un proveedor se **verifica por teléfono** a un número que ya estaba en el ERP, nunca al del correo, y lo aprueba alguien distinto de quien lo pide. Ni el correo de «Inés» ni el de «Marta» deberían bastar.

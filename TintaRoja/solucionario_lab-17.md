# Solucionario · Laboratorio 17 (no incluir en lab-17.zip)

**0. Comprobación previa.** `sha256sum -c SHA256SUMS.txt` da OK. El listado tiene 543 mensajes (bandeja de entrada, enviados y eliminados) del 15/10 al 04/11. El 02/11 llegaron 34 a la bandeja de entrada, «una treintena».

**1. El correo malicioso** (fila del 02/11 08:41:17; en el PST, `Message00217`):

| Campo | Valor |
| --- | --- |
| Remitente mostrado (From) | `Ediciones Atalaya - Facturación <facturacion@ediciones-atalaya.example>` |
| Reply-To | `liquidaciones.atalaya@mail-anon.example` |
| Return-Path | `<bounce@ediciones-atalaya.example>` |
| Asunto | `Liquidación de devoluciones octubre - FRA-2026-1187` (codificado en `=?UTF-8?Q?…?=`) |
| Message-ID | `<a91c7e2f40b14e6d9f3c.FRA-2026-1187@ediciones-atalaya.example>` |
| Recepción | **02/11/2026 08:41:17 UTC** (09:41 en Valencia), según la `Received` de `mail01.meridiano.local` |

El `Date` dice 09:41:09 +0100: lo escribe el remitente y no es fiable, aunque aquí cuadra.

**2. Las cabeceras Received, de abajo arriba.**
1. `from fact-srv02.edicionesatalaya.local (unknown [192.168.40.12]) by mx1.ediciones-atalaya.example … 09:41:11 +0100`. La añadió el servidor del atacante. Menciona un equipo «interno» de Atalaya para parecer legítimo, pero **no es fiable**: cualquiera puede escribir esa línea.
2. `from mx1.ediciones-atalaya.example (mx1.ediciones-atalaya.example [203.0.113.45]) by mx-in.meridianodistribucion.example … 08:41:16 +0000`. **Es la primera que escribe un servidor de Meridiano.** La IP entre corchetes es la que vio la pasarela al otro lado de la conexión TCP: **203.0.113.45**, la **IP de origen fiable**. El nombre `mx1.ediciones-atalaya.example` lo declara el servidor remoto (HELO) y no prueba nada.
3. `from mx-in… (10.10.5.20) by mail01.meridiano.local … 08:41:17`. El paso de la pasarela al Exchange interno.
4. `from mail01… by mail01…`. Un paso interno de Exchange.

Las horas son coherentes: 09:41:11 +0100 = 08:41:11 UTC, y luego 08:41:16 y 08:41:17. No hay retrocesos.

**No son fiables**, porque las escribe el remitente: `From`, `Reply-To`, `To`, `Subject`, `Date`, `Message-ID`, `X-Mailer` y la `Received` más antigua. `Return-Path` lo es solo en parte: es el remitente del sobre SMTP, que declara el emisor, aunque es el dominio que comprueba SPF.

**3. SPF, DKIM y DMARC** (`Authentication-Results` de `mx-in`, un servidor de Meridiano, así que es fiable):
- **SPF = fail:** 203.0.113.45 no está autorizada para `ediciones-atalaya.example`.
- **DKIM = none:** el mensaje no está firmado.
- **DMARC = none:** el dominio, recién registrado, **no publica política DMARC**.

**Por qué llegó a la bandeja de entrada.** Sin política DMARC, un fallo de SPF no obliga a rechazar ni a poner en cuarentena. La pasarela solo lo usó como uno de los factores de su puntuación de spam: 3,9, por debajo del umbral de 6,0 (`X-Meridiano-Spam-Score`). El antivirus no vio nada porque el mensaje **no tiene adjunto**: el fichero estaba al otro lado de un enlace. Exchange le dio SCL 1.

**4. Técnica de suplantación.**
- **Los correos legítimos** vienen de `facturacion@edicionesatalaya.example`, sin guion, con un nombre mostrado distinto («Grupo Editorial Atalaya - Facturación»). Pasan SPF, DKIM (`d=edicionesatalaya.example`) y DMARC (`p=quarantine`) y salen del servicio de correo de Atalaya (192.0.2.141), con `X-Mailer: Microsoft Outlook 16.0`.
- **El malicioso** viene de `ediciones-atalaya.example`, **con guion**, desde un servidor propio (203.0.113.45) y con `X-Mailer: PHPMailer 6.9.1`, un envío automatizado.
- **Técnica:** un **dominio parecido** (*lookalike* o *typosquatting*), más la **suplantación del nombre mostrado** («Ediciones Atalaya - Facturación») y un **Reply-To** a un servicio anónimo, para recibir las respuestas sin usar el dominio falso.
- **No es suplantación directa:** el dominio real de Atalaya, con DMARC en cuarentena, la habría frenado.
- **No es una cuenta comprometida:** no sale de la infraestructura de Atalaya.

**5. El cuerpo HTML.**
- **El enlace:** el texto visible es **«Descargar liquidación (PDF)»**, un botón, pero el `href` apunta a **`https://atalaya-docs.example/liq/FRA-2026-1187.zip`**. Es un ZIP, en un tercer dominio que tampoco es de Atalaya.
- **El logotipo:** es una **imagen remota**, `https://atalaya-docs.example/img/logo_atalaya.png?u=bGZlcnJlcg`. El parámetro `u` es `lferrer` en Base64, así que es una **baliza de seguimiento**: si Outlook descarga las imágenes, el atacante sabe que Lucía abrió el correo y cuándo.
- **Ingeniería social:** firma de una persona real de Atalaya, las tres cabeceras de la editorial, el pie de protección de datos copiado de los correos auténticos y la excusa del tamaño para no adjuntar el fichero.
- **Cómo hay que examinarlo:** en un editor de texto, nunca en un navegador ni en Outlook, que podrían cargar la baliza.

**6. El SHA-256 del .eml.**
- **Qué garantiza:** que el mensaje exportado (`Message00217.eml`, 6.812 bytes) no ha cambiado desde su extracción. Cualquier persona puede volver a exportarlo del PST original, cuyo SHA-256 también está en el manifiesto, y obtener el mismo valor. No prueba que el mensaje sea auténtico, sino que es **el mismo** que se analizó.
- **Cómo citarlo:** como anexo del informe, con su origen y su hash. Por ejemplo: «Anexo 7. Mensaje `Message00217` del buzón de lferrer (EV-06, PST SHA-256 `…`), exportado en formato .eml con pffexport 20240414 el 12/11/2026. SHA-256: `…`». Incluye también una captura de la vista y el texto completo de las cabeceras.

**7. Indicadores y regla.**

Indicadores de correo para el sector:
- **Dominios de envío y entrega:** `ediciones-atalaya.example` (From, Return-Path, Message-ID y HELO `mx1.ediciones-atalaya.example`) y `atalaya-docs.example` (enlace y baliza).
- **Respuestas:** `liquidaciones.atalaya@mail-anon.example`.
- **IP de envío:** 203.0.113.45.
- **Asunto:** `Liquidación de devoluciones … - FRA-2026-NNNN`. Cambiará en cada víctima.
- **Rasgos técnicos:** `X-Mailer: PHPMailer 6.9.1`, SPF fail sin DKIM, un botón que enlaza a un `.zip` y una imagen remota con `?u=<Base64 del usuario>`.

**Regla sencilla.** Cualquiera de estas habría bloqueado el mensaje:
- **Rechazar** el correo de dominios que fallan SPF y no tienen DKIM válido cuando el nombre mostrado contiene el nombre de un proveedor conocido. Más general: una lista de dominios de proveedores (`edicionesatalaya.example`…) y una alerta o cuarentena para dominios a una o dos ediciones de distancia (guiones, letras cambiadas).
- **Marcar** los mensajes de dominios registrados hace menos de 30 días.
- **Poner en cuarentena** los mensajes externos con enlaces directos a `.zip`, `.iso` o `.lnk`.

La medida de fondo, que Meridiano adoptó esa tarde, es publicar DMARC en `p=reject` y pedir lo mismo a las editoriales. Aun así, DMARC protege del uso **del propio dominio**, no de los dominios parecidos.

**Para profundizar (respuesta esperada).**
- **Remitentes con «atalaya»:** el 20/10 (y su respuesta) y el 28/10, desde `edicionesatalaya.example`, son **legítimos**. Pero el **22/10 a las 07:48:26** llega **«Actualización de contactos de facturación»**, de `administracion@ediciones-atalaya.example`, el **mismo dominio falso**, once días antes del ataque. Lucía lo leyó y no respondió.
- **Qué indica:**
  - el dominio ya existía y estaba operativo el 22/10;
  - el atacante **sondeó** el buzón: comprobó que la dirección existía, que sus correos pasaban los filtros y, probablemente con una baliza, que Lucía los abría;
  - además, confirmó **quién lleva las liquidaciones de Atalaya**.
- **Por qué importa:** la preparación empezó antes de noviembre. Esto apoya la hipótesis de Clara de que Tinta Roja no empezó el 2 de noviembre. Hay que buscar ese mensaje en todos los buzones y en los registros de la pasarela.

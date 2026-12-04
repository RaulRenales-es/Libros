# Solución del laboratorio 17: recuperar lo borrado

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Verificación

Descomprime `L17_EV08_inavarro_RecoverableItems.zip` y calcula el SHA-256 de cada `.eml` (`sha256sum */*/*.eml` o `Get-FileHash`). Únelo con la columna `SHA-256 (exportación)` del informe por la ruta (`Item path`): **54 de 54 coinciden**. Ningún fichero falta ni sobra. Comprueba también el propio ZIP con `SHA256SUMS.txt` y `MANIFIESTO.txt`.

## 2. Clasificación

54 elementos: Atacante a Sergio 3, Phishing interno 38, Respuesta de compañero (regla ...) 5, Legítimo 8.

| Grupo | Mensajes | De → para | Fechas | Carpeta | Por qué está ahí |
| --- | --- | --- | --- | --- | --- |
| Correos del atacante a Sergio | 3 | inavarro → sparedes | 12/01, 13/01, 19/01 | Deletions | Doble borrado del atacante (Enviados → Eliminados → recuperables) |
| Phishing interno | 38 | inavarro → 38 compañeros | 15/01 07:40–07:51 | Deletions | 76 DELETE de Graph a las 07:52–07:53 |
| Respuestas de compañeros | 5 | compañeros → inavarro | 15/01 08:09–09:02 | Deletions | Regla `...`: «eliminar» |
| Legítimos | 8 | boletines; citas de calendario | 12/01–26/01 | Deletions / Versions | Borrado normal de Inés; versiones creadas por la retención |

Los 46 de interés son los del libro. Un matiz sobre las respuestas: la acción «eliminar» de una regla mueve el mensaje a **Elementos eliminados**, no a recuperables. Que estén en `Deletions` indica que alguien vació después Elementos eliminados de Inés; no hay `SoftDelete` del atacante sobre ellas en el UAL, así que lo más probable es que fuera la propia directiva de retención de la carpeta (MRM) o que Inés vaciara la carpeta. Merece una línea en el informe como cuestión abierta.

Los 6 elementos de `Versions` existen porque, desde las 15:34 del 26/01, la retención guarda una copia de cada elemento modificado.

## 3. El correo del 12/01 10:22:40

Fichero `001_20270112_102242_inavarro.eml`. Hasta ahora teníamos el `POST /me/sendMail` (Graph), el `Send` (UAL) y la línea del seguimiento: sabíamos **que** Inés había escrito a Sergio y que se borró. El `.eml` aporta **qué decía**:

> Lo he hablado con Marta esta mañana y está validado, puedes hacer el cambio de cuenta de Van Dijk en el ERP y pagar las facturas de diciembre a la nueva cuenta.

Y además: que respondía al mensaje del dominio parecido (texto citado), que se envió con `X-MS-Exchange-Organization-ClientAppId` = 3b8f6d1e-5a0c-4e27-9c71-8d2f4a6b9e03 desde 203.0.113.91, y que Marta, citada como garantía, estaba de viaje. Es la prueba que convierte a Sergio de responsable a víctima.

## 4. Retención

- Segundo borrado (`SoftDelete`): **12/01 10:23:05**.
- Retención de elementos eliminados por defecto: 14 días → vencía el **26/01 a las 10:23**.
- Seguía porque el **asistente de carpetas administradas** aún no había pasado por el buzón, y a las **15:34 del 26/01** Pablo aplicó la retención por litigio (`Set-Mailbox -LitigationHoldEnabled $true`, UAL del laboratorio 14). Desde ese momento, nada de `Recoverable Items` se purga. Cinco horas de margen.

## 5. Las cinco respuestas

| Hora UTC | De | Texto |
| --- | --- | --- |
| 08:09:58 | lgarcia | ¿Esto es tuyo? Me ha pedido la contraseña dos veces y la notificación decía Ámsterdam. Creo que es phishing. |
| 08:12:41 | mhernandez | Inés, no me abre el documento. ¿Es fiable? Me parece sospechoso. |
| 08:18:20 | bcampillo | Te han hackeado? Me ha llegado esto raro |
| 08:31:07 | jortiz | Inés, esto parece sospechoso, ¿lo has enviado tú? |
| 09:02:55 | amoreno | Ojo que creo que te han hackeado la cuenta, avisa a Sistemas. |

La detección **humana** funcionó: cinco de 38 personas desconfiaron en menos de 80 minutos, y Laura además lo notificó con el botón (08:10:31, seguimiento de mensajes). Falló el **circuito**: todas escribieron a Inés, que es justamente la cuenta comprometida, y la regla `...` se tragó los avisos. Solo el informe de Laura llegó a Microsoft, y nadie en Citrimed lo revisaba. Lección: los avisos de phishing deben ir a un buzón de seguridad, no al remitente.

## 6. Metadatos del PDF

- `Producer: Microsoft: Print To PDF` y `Creator`/`Author` vacíos: se **imprimió a PDF** desde una aplicación en un **Windows** (la impresora virtual de Windows no rellena autor ni aplicación).
- `Create Date 2027:01:11 16:38:12+01:00` = **15:38:12 UTC del 11/01**: 46 minutos después del registro del dominio parecido (14:52:08) y menos de cinco horas después de leer el buzón de Marta. La zona horaria +01:00 indica que el equipo estaba configurado en hora de Europa central, coherente con el `DESKTOP-K7Q2MV9`.
- Una sola página y tres imágenes: logotipo, firma y sello.

## 7. Las imágenes

| Imagen del PDF | SHA-256 (inicio) | Coincide con |
| --- | --- | --- |
| 0, logotipo | d9854d8130238605… | `image001.png` de la firma de los correos auténticos de Joost (tres correos de B02-mrobles) |
| 1, firma manuscrita | 12609f1b6209214c… | Firma de la página 4 de `Contrato_transporte_2025_firmado.pdf`, adjunto del correo de Joost del 11/02/2025 en el buzón de Marta |
| 2, sello bancario | b235402a4e718e76… | Nada: fabricado o tomado de fuera |

El logotipo y la firma salieron **del buzón de Marta**. El contrato de 2025 es uno de los 167 mensajes que el atacante leyó el 11/01 (laboratorio 15): el documento falso se fabricó con material de Citrimed.

## 8. eDiscovery frente al cuaderno

Casi todo coincide (rol a las 08:52:14, caso a las 09:04:31, búsquedas y exportaciones a las horas anotadas). Dos diferencias:

- El cuaderno dice 08:50 para el rol; el UAL, **08:52:14**. Diferencia menor de anotación.
- El cuaderno dice que las **seis** exportaciones se descargaron el 27/01 entre 11:40 y 12:20. El UAL tiene cinco descargas ese día y la de **B05-nvera el 28/01 a las 09:12:44**. La cadena de custodia de B05 de las 12:30 del 27/01 es, por tanto, incorrecta: hay que corregir el cuaderno con una entrada nueva (sin borrar la anterior), documentar el hash de B05 del día 28 y explicarlo en el informe. Es exactamente el tipo de error que un perito contrario encontraría.

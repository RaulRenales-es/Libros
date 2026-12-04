# Solución del laboratorio 14: las reglas del atacante

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Operaciones sobre reglas

1.204 operaciones sobre reglas (más 8 `Set-Mailbox`):

| Operación | Cliente | Registros |
| --- | --- | --- |
| UpdateInboxRules | Outlook escritorio (MAPI) | 1.144 |
| New-InboxRule | Outlook en la web | 37 |
| Set-InboxRule | Outlook en la web | 11 |
| Remove-InboxRule | Outlook en la web | 9 |
| Remove-InboxRule | PowerShell | 3 |

La mayoría son `UpdateInboxRules` porque **Outlook de escritorio no llama a cmdlets**: guarda las reglas como un bloque en el buzón por MAPI y el UAL registra una operación genérica cada vez que la persona crea, cambia o reordena reglas en el asistente. El detalle (`RuleOperation`, `RuleName`) va en `OperationProperties`. Las reglas creadas desde Outlook en la web o PowerShell, en cambio, generan `New-InboxRule`, `Set-InboxRule` y `Remove-InboxRule` con todos los parámetros.

## 2. Las reglas maliciosas

Filtrando las `New-InboxRule` por las IP y sesiones del atacante (203.0.113.88 y los proxies residenciales) quedan tres:

| Hora UTC | Buzón | Regla | Condición | Acción | Origen |
| --- | --- | --- | --- | --- | --- |
| 07/01 08:47:19 | inavarro | `..` | Remitente contiene `vandijkkoelvervoer.example` | Mover a Fuentes RSS, marcar leído, detener | OWA, 203.0.113.88 |
| 15/01 07:53:55 | inavarro | `...` | Asunto o cuerpo: phishing, hackeado, fraude, sospechoso, virus, no lo he enviado | Borrar, detener | OWA, 2001:db8:4a1c:7::51 |
| 15/01 08:23:10 | asoto | `.` | Asunto: No se puede entregar, Undeliverable, Unzustellbar | Borrar | OWA, 203.0.113.88 |

En `L14_EV06_inbox_rules.json` aparecen las tres con el mismo nombre, el mismo `Identity` que el `ObjectId` del UAL y las mismas condiciones y acciones. No hay `Set-InboxRule` sobre ellas: nadie las modificó. Las tres se borran el 26/01 entre las 19:39:04 y las 19:39:42 con `Remove-InboxRule` desde PowerShell (adm-portuno), después de la exportación de las 18:15.

## 3. Qué hacía cada una

- **`..`**: cualquier correo cuyo remitente contenga el dominio **real** de Van Dijk va a Fuentes RSS (una carpeta que nadie abre), marcado como leído, y no se evalúan más reglas. Inés deja de ver a Joost y a sus compañeros, que preguntan por qué no se pagan las facturas. El dominio falso, `vandijk-koelvervoer.example`, **no contiene** la cadena (tiene un guion), así que los mensajes del atacante sí llegan a la bandeja.
- **`...`**: cualquier mensaje que hable de phishing o de una cuenta hackeada se borra antes de que Inés lo vea. Se creó 2 minutos después de terminar el phishing interno, a la espera de las respuestas. De las cinco respuestas de compañeros, borró 5 (lgarcia, mhernandez, bcampillo, jortiz, amoreno); todas, porque las cinco contenían alguna de las palabras de la condición. Ninguno de los cinco avisos llegó a Inés.
- **`.`**: en el buzón de Andrea, borra los informes de no entrega en tres idiomas.

## 4. Fuentes RSS

**23 mensajes**: once de Joost de Vries, siete de otras personas de Van Dijk y cinco respuestas automáticas de su sistema de tickets. Todos marcados como leídos. El primero, 08/01 09:41 hora local, «Albarán 2027-0108 Rotterdam-Molina»; el último, 25/01 12:30, «[Ticket #DEB-48124] Automatisch antwoord / Automatic reply». Las horas del CSV son locales (UTC+1); en el seguimiento de mensajes, una hora menos.

Si Inés hubiera abierto la carpeta habría visto los recordatorios de Van Dijk con las facturas sin pagar, y que Joost escribía desde `vandijkkoelvervoer.example`, no desde `vandijk-koelvervoer.example`: el fraude habría salido a la luz una semana antes.

## 5. El reenvío de asoto

- **Configuración**: `Set-Mailbox` a las 08:20:05 del 15/01 desde 203.0.113.88 (OWA): `ForwardingSmtpAddress` = `smtp:andrea.soto.export@freemail.example`, `DeliverToMailboxAndForward` = True. La configuración del 26/01 lo confirma (`WhenChanged` 15/01 08:20:05).
- **Bloqueo**: la directiva antispam saliente `Default` tiene `AutoForwardingMode` = `Automatic`, que hoy equivale a **desactivado** para el reenvío externo automático. El dominio remoto `*` permitía el reenvío (`AutoForwardEnabled` = True), pero basta con que uno de los dos lo impida.
- **Intentos**: 287 mensajes con estado `Failed`, del 15/01 09:08:56 al 26/01 19:07:27, y 287 informes de no entrega.
- **Código**: `550 5.7.520 Access denied, Your organization does not allow external forwarding`.

Ningún mensaje de Andrea salió por esta vía. Se desactivó el 26/01 a las 19:40:21.

## 6. Por qué la regla `.`

Porque cada intento fallido genera un **informe de no entrega** en el buzón de Andrea (287 en once días). Sin la regla, Andrea habría visto cientos de «No se puede entregar» dirigidos a una dirección que no conoce y habría avisado. El atacante creó el reenvío a las 08:20:05 y la regla tres minutos después, a las 08:23:10, **antes** del primer intento de reenvío (15/01 09:08:56): sabía que el reenvío externo suele estar bloqueado y se adelantó a los NDR. Reenvío y regla son una pareja clásica; cuando encuentres uno, busca el otro.

## 7. Otras reglas sospechosas en el tenant

Filtrando por nombres de uno o dos caracteres o con `ForwardTo`/`RedirectTo`:

| Buzón | Regla | Acción | Valoración |
| --- | --- | --- | --- |
| asoto | `.` | Si el asunto contiene No se puede entregar, Undeliverable o Unzustellbar, eliminar | Maliciosa |
| efuster | `x` | Si el remitente contiene «newsletter», mover a Elementos eliminados | Legítima: nombre mínimo, pero solo mueve boletines y no hay ninguna operación sobre ella en el periodo (es anterior) |
| inavarro | `..` | Si el remitente contiene «vandijkkoelvervoer.example», mover a Fuentes RSS, marcar como leído y detener | Maliciosa |
| inavarro | `...` | Si el asunto o el cuerpo contiene phishing, hackeado, fraude, sospechoso, virus o no lo he enviado, eliminar y detener | Maliciosa |
| jortiz | `Booking a logística` | Si el asunto contiene «Booking», reenviar a logistica@citrimed.example | Legítima: reenvío interno, la persona la reconoce |
| rrhh | `Copia a nóminas` | Si el asunto contiene «baja» o «alta», reenviar a gestoria@asesoria-levante.example | Legítima: reenvío externo a la gestoría, documentado por RR. HH.; revisar si debe seguir |

Ninguna otra es del atacante. El reenvío del buzón compartido `facturas` a `cobros` es interno y antiguo. La de `rrhh` reenvía fuera; no es maliciosa, pero el reenvío automático externo está bloqueado por la directiva y es probable que **tampoco funcione** (merece revisarse con RR. HH.).

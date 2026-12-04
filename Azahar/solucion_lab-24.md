# Solución del laboratorio 24: el informe

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


Este laboratorio no tiene una única respuesta correcta. Lo que sigue es una solución de referencia: úsala para comparar, no para copiar.

## 1. Resumen ejecutivo (modelo)

> **Qué ocurrió.** Entre el 7 y el 26 de enero de 2027, un grupo delictivo entró en las cuentas de correo y de trabajo de cuatro empleados de Citrimed. Lo consiguió con un correo engañoso enviado desde la cuenta, también robada, de un proveedor habitual. Con ese acceso leyó la correspondencia con el transportista Van Dijk, creó una dirección casi idéntica a la de Van Dijk y pidió que se le pagara en otra cuenta. Para que el cambio pareciera aprobado, escribió a Contabilidad desde la cuenta de una compañera, por correo y por Teams.
>
> **Impacto económico.** Se pagaron 1.284.350,00 € en dos transferencias (14 y 21 de enero). El banco de destino ha congelado 612.000,00 €. La pérdida provisional es de 672.350,00 €.
>
> **Impacto sobre los datos.** El atacante tuvo acceso a 4.893 correos con datos personales de 212 empleados y se llevó 1.462 documentos de Finanzas, entre ellos las nóminas de 2026 de toda la plantilla. Se ha notificado a la Agencia Española de Protección de Datos y se ha informado a la plantilla.
>
> **Estado.** El acceso se cortó el 26 de enero por la noche. Sus 37 intentos de volver han fracasado. La vigilancia reforzada sigue hasta el 26 de febrero.
>
> **Por qué fue posible.** La verificación en dos pasos que usamos no resiste este tipo de robo; una protección para Finanzas estaba configurada pero en modo de prueba; cualquier empleado podía autorizar aplicaciones externas; el servicio de soporte concedió un acceso temporal por teléfono; los avisos automáticos de seguridad no llegaban a nadie, y un cambio de cuenta bancaria se aceptaba si se confirmaba por correo.
>
> **Decisiones pendientes.** (1) Licencias de protección avanzada para las 310 cuentas de oficina. (2) Llaves de seguridad físicas para Finanzas, Dirección y Sistemas. (3) Nuevo procedimiento: todo cambio bancario se confirma por teléfono. (4) Revisión del procedimiento del servicio de soporte con SoporteNet.

Preguntas típicas de un lector no técnico (y que el resumen debe responder): ¿«robar la sesión» quiere decir que sabían la contraseña?, ¿se puede recuperar el resto del dinero?, ¿estamos seguros de que ya no están dentro?, ¿alguien de la empresa hizo algo mal?

## 2. Limitaciones

1. **Registros de inicio de sesión del portal**: 30 días con P1. Los anteriores al 27/12 solo están en la cuenta de almacenamiento, que existía por casualidad (90 días).
2. **Identity Protection con P1**: detecciones sin tipo ni nivel (`generic`, `hidden`).
3. **Auditoría Estándar**: 180 días de UAL y sin los eventos de la auditoría Premium (`SearchQueryInitiatedExchange`, `Send` en algunos casos); las búsquedas en el correo solo se conocen por Graph, que existía por la misma casualidad.
4. **`MailItemsAccessed`** se limita a 1.000 registros por buzón en 24 h (hubo un día limitado en el buzón de Marta, sin relación con el atacante).
5. **`ResponseSizeBytes`** de Graph es una estimación del volumen, no de los datos únicos.
6. **Teams** no registra `AppAccessContext`: la atribución de los mensajes es por IP y cliente.
7. **No hay visibilidad del equipo del atacante** (`DESKTOP-K7Q2MV9` es un registro en la nube, no un equipo que se pueda examinar) ni de los servidores del dominio parecido.
8. **Elementos de más de 14 días** borrados antes de la retención (26/01 15:34) pueden haberse perdido; el correo del 12/01 se salvó por horas.
9. **Fuentes humanas** (horas de llamadas, viajes) tienen precisión de minutos o de días.

## 3. Seis hallazgos (uno de ejemplo completo)

| Campo | Hallazgo 4: alcance del acceso al correo |
| --- | --- |
| Afirmación | El atacante accedió a 4.893 mensajes distintos de los buzones de inavarro, mrobles, asoto y nvera entre el 07/01 y el 26/01. |
| Evidencia | EV-05 `MailItemsAccessed` filtrado por las sesiones del atacante (anexo D, consulta 15.1) y EV-04 peticiones `GET /me/messages/{id}` de PDF Sync (consulta 15.2), traducidas con el índice de EV-08. Las dos fuentes coinciden para la aplicación. |
| Certeza | Alta: ningún registro del atacante es *Sync* ni está limitado; todos los accesos son *Bind* de mensajes concretos. |
| Alternativas descartadas | Que leyera más mensajes por sincronización (no hay *Sync*); que accediera a otros buzones delegados (no hay registros en facturas, cobros, rrhh, exportacion ni pedidos). |
| Limitaciones | No se puede saber si guardó copia ni qué leyó con atención; la cifra es de acceso, no de exfiltración. |

Los otros cinco, en una línea cada uno: (1) robo de la sesión de inavarro por AiTM el 07/01 08:03:51 y reutilización a las 08:09:35; (2) persistencia mediante Authenticator, dispositivo registrado y aplicación OAuth; (3) suplantación de Van Dijk con dominio registrado el 11/01 y confirmación desde la cuenta de inavarro; (5) exfiltración de 1.462 ficheros de SharePoint el 18/01; (6) toma de la cuenta de nvera mediante TAP emitido por el help desk tras una llamada.

## 4. Tabla para el artículo 33

| Dato | Contenido |
| --- | --- |
| Momento de conocimiento | 26/01/2027, tarde (ver apartado 5) |
| Naturaleza | Confidencialidad: acceso no autorizado a correo y exfiltración de documentos por un tercero malicioso |
| Categorías de interesados | Empleados de Citrimed; en menor medida, contactos de proveedores y clientes |
| Número de interesados | Correo: 212 empleados. SharePoint: 640 empleados (nóminas de 2026). Total: 640 (el primer grupo está incluido en el segundo) |
| Categorías de datos | Identificativos, de contacto, bancarios (IBAN de nómina), económicos (salario), y un dato de salud (justificante médico) |
| Número de registros | 4.893 mensajes y 1.462 ficheros (1.064 nóminas) |
| Consecuencias probables | Fraude y suplantación dirigidos a empleados (phishing con datos reales), uso de IBAN, extorsión, publicación |
| Medidas | Contención del 26/01, cambio de contraseñas y métodos, bloqueo de la app y del dispositivo, retención por litigio, comunicación a la plantilla con recomendaciones, vigilancia 30 días, denuncia |

## 5. Momento de conocimiento

Defendería el **26/01 por la tarde**, cuando Faro confirmó en los inicios de sesión de inavarro la sesión robada y su uso desde el extranjero (en torno a las 16:30–17:00 UTC). Antes de eso, la llamada de las 08:30 revelaba un **fraude de pago**, pero no había un grado razonable de certeza de que hubiera datos personales comprometidos: podía ser un fraude externo sin acceso a los sistemas. Las directrices del CEPD hablan de «grado razonable de certeza» de que se ha producido un incidente que afecta a datos personales. Con ese momento, el plazo de 72 horas vence el **29/01 por la tarde**; la notificación inicial del 29/01 a las 13:40 hora local está dentro. La ampliación del 01/02 por SharePoint es correcta como notificación por fases (art. 33.4). Lo que no debe hacerse es tomar como momento de conocimiento el del informe final.

## 6. Registro de acciones frente a los registros

Cruzando `L24_registro_acciones_faro.csv` con el UAL (laboratorios 17 y 22) y la auditoría de Entra:

- Todas las acciones del registro tienen su evento, a la hora indicada, salvo una **diferencia**: el registro dice que las seis exportaciones se descargaron el 27/01 entre 11:40 y 12:20; el UAL muestra la de **B05-nvera el 28/01 a las 09:12:44** (laboratorio 17).
- **Falta una acción** en el registro y no la vas a encontrar en el UAL ni en la auditoría de Entra: la **asignación del rol de lectura de datos (RBAC) sobre la cuenta de almacenamiento `stcitrimedlogs`** a faro.ir, imprescindible para descargar EV-01, EV-02 y EV-04. Esa operación queda en el **registro de actividad de Azure** (`Microsoft.Authorization/roleAssignments/write`), que no forma parte de las evidencias. La pregunta correcta es «¿cómo leímos la cuenta de almacenamiento?»: si el registro de acciones no lo explica, está incompleto. Debe añadirse, con su hora del registro de actividad de Azure, y revertirse.
- Y una acción revertida a medias: los roles Global Reader y Security Reader siguen asignados a faro.ir (laboratorio 22).

## 7. Diez recomendaciones

| # | Recomendación | Causa que corrige | Responsable | Plazo |
| --- | --- | --- | --- | --- |
| 1 | Activar CA05 y ampliarla a Dirección | Puerta 2 | Sistemas | 15 días (ya activada el 26/01) |
| 2 | Consentimiento de usuario restringido y flujo de aprobación | Puerta 4 | Sistemas | 15 días (ya hecho) |
| 3 | Buzón `seguridad@` como destinatario de todas las alertas, revisión diaria | Puerta 6 | Sistemas | 15 días |
| 4 | Verificación telefónica de todo cambio bancario a un número del maestro, con segunda aprobación en el ERP | Puerta 5 | Finanzas | 15 días |
| 5 | Help desk: ningún TAP ni restablecimiento de MFA sin videollamada o presencia y aprobación del responsable | Puerta 7 | SoporteNet / Sistemas | 30 días |
| 6 | Llaves FIDO2 o Windows Hello para Finanzas, Dirección y Sistemas; protección de tokens | Puertas 1 y 2 | Sistemas | 90 días |
| 7 | Entra ID P2 y Defender para Office 365 (riesgo en CA, suplantación de dominios) | Puertas 3 y 6 | Dirección | 90 días |
| 8 | Retención de registros de un año y envío a un SIEM; Auditoría Premium | Investigaciones futuras | Sistemas | 90 días |
| 9 | Acceso externo de Teams solo con dominios permitidos; bloquear cuentas personales | Vía no usada aquí, abierta | Sistemas | 30 días |
| 10 | Formación y simulacros de BEC para Finanzas y Compras; botón Notificar hacia `seguridad@` | Puertas 1 y 5 | RR. HH. / Sistemas | 6 meses |

## 8. Revisión de estilo

Busca y corrige: «el atacante, **claramente experto**, …» (juicio sin evidencia → «el atacante usó un proxy AiTM y proxies residenciales»); «Sergio **no comprobó**…» (juicio sobre una persona → «el cambio se verificó por correo, conforme al procedimiento vigente»); «**probablemente** robaron todo el correo» (sin referencia → la cifra de 4.893 con su consulta); «un **grave** fallo del help desk» (→ «se emitió un TAP tras una verificación con datos disponibles para un tercero»); cualquier hora sin zona; cualquier cifra sin evidencia. Regla: cada frase del apartado 4 debe poder señalar su EV-xx.

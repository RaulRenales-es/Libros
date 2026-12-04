# Solución del laboratorio 20: lo que Microsoft sabía

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Usuarios en riesgo el 26/01

| Usuario | Nivel | Estado | Desde (UTC) | Relación con el caso |
| --- | --- | --- | --- | --- |
| inavarro | high | atRisk | 07/01 08:58:14 | Toma de cuenta por AiTM |
| asoto | medium | atRisk | 15/01 08:41:27 | AiTM del phishing interno |
| nvera | medium | atRisk | 18/01 17:20:41 | TAP del help desk |
| lgarcia | low | atRisk | 16/01 13:44:02 | Fatiga de MFA (contraseña comprometida, no aprobó) |
| portuno | low | atRisk | 15/01 09:12:30 | Contraseña capturada en el AiTM; bloqueado por CA03 y CA05 |
| jortiz | low | atRisk | 28/11/2026 19:03:11 | Ajeno al caso: viaje a Reino Unido (198.51.100.230) |

Los tres del libro (inavarro, asoto, nvera) y **dos más con riesgo bajo que también son del caso**: lgarcia y portuno. El de jortiz es anterior y ajeno; lleva dos meses sin que nadie lo descarte.

## 2. Historial de inavarro

- 07/01 08:58:14: pasa a **high / atRisk** (detección offline de los inicios del AiTM, 08:03:51, y de la reutilización, 08:09:35).
- 08/01 07:55:02 y 15/01 07:46:51: nuevas detecciones en tiempo real (primer acceso desde los proxies y el día del phishing). El nivel ya era alto; no cambia.
- 26/01 19:08:40: **remediated**, `adminGeneratedTemporaryPassword`, por adm-portuno: el cambio de contraseña de la contención cierra el riesgo.

Diecinueve días en riesgo alto sin que nadie mirara. Ninguna directiva de acceso condicional basada en riesgo (requiere P2) actuó.

## 3. Detecciones con P1

10 detecciones. Con Entra ID P1 cada una aparece como **`riskEventType` = `generic`** («riesgo adicional detectado»), con `riskLevel` y `riskDetail` = `hidden` y el agente de usuario oculto. Sí se ven el usuario, la IP, la ubicación, la hora de la actividad y la de la detección, y si fue en tiempo real u *offline*. Con **P2** sabrías el tipo (*anomalous token*, *unfamiliar sign-in properties*, *attacker in the middle*, *password spray*…), el nivel de cada detección, el informe de inicios de sesión de riesgo completo y podrías usar riesgo en el acceso condicional. Aun así, la IP y la hora bastan para enlazar cada detección con el ataque.

## 4. Alertas y su causa

| Alerta (UTC) | Directiva | Severidad | Actividad del atacante que la provoca |
| --- | --- | --- | --- |
| 15/01 08:10:44 | Email reported by user as malware or phish | Low | lgarcia pulsa Notificar (08:10:31) sobre el phishing interno enviado por la aplicación a las 07:40–07:51 |
| 15/01 08:20:51 | Creation of forwarding/redirect rule | Informational | `Set-Mailbox` de asoto a las 08:20:05 desde 203.0.113.88 (reenvío a freemail) |
| 15/01 08:35:02 | Suspicious email forwarding activity | High | Los primeros intentos de reenvío externo del buzón de asoto (bloqueados) |

Las otras cuatro alertas del periodo (tres de ZAP y una de cola de mensajes del ERP) no tienen relación con el caso. No hubo alerta por las reglas `..` y `...` de Inés: la directiva de reglas de reenvío solo salta con reenvío o redirección, no con mover o borrar.

## 5. Destinatarios

Todas las directivas notifican a **`TenantAdmins`**: los administradores globales. Son tres cuentas (adm-portuno, emergencia, admin) **sin licencia y sin buzón**. Las notificaciones se enviaron (`NotificationSent` = True) a direcciones que no existen como buzón: **nadie podía leerlas**. La cuenta diaria de Pablo (portuno) sí tiene buzón, pero no es administradora y no está entre los destinatarios. Además, todas siguen en estado `New`: nadie abrió el portal de Defender en once días.

## 6. Qué se sabía y cuándo

| Señal | Primera detección (UTC) | Retraso desde la actividad | Destino | Acción |
| --- | --- | --- | --- | --- |
| Usuario en riesgo alto: inavarro | 07/01 08:58 | 55 minutos (desde 08:03) | Informe de Identity Protection | Ninguna |
| Correo notificado como phishing por lgarcia | 15/01 08:10 | 30 minutos (desde 07:40) | Administradores globales (sin buzón) | Ninguna |
| Regla de reenvío: asoto | 15/01 08:20 | 1 minuto | Administradores globales (sin buzón) | Ninguna |
| Reenvío sospechoso: asoto | 15/01 08:35 | 15 minutos | Administradores globales (sin buzón) | Ninguna |
| Usuario en riesgo medio: asoto | 15/01 08:41 | 43 minutos (desde 07:58) | Informe de Identity Protection | Ninguna |
| Usuario en riesgo medio: nvera | 18/01 17:20 | 28 minutos (desde 16:52) | Informe de Identity Protection | Ninguna |
| Usuario en riesgo bajo: portuno y lgarcia | 15/01 09:12 y 16/01 13:44 | 42 minutos | Informe de Identity Protection | Ninguna (no está en la tabla del libro) |

## 7. Daño evitable

- **Actuando el 07/01 a las 08:58** (riesgo alto de Inés): el atacante solo habría tenido 55 minutos. Sin registro del dispositivo (08/01), sin aplicación (09:18 del 07/01 era inminente, quizá ya consentida), sin lectura del buzón de Marta ni dominio parecido: **los dos pagos (1.284.350 €)**, la exfiltración de SharePoint y la de correo se habrían evitado casi por completo. Se habrían perdido los 214 mensajes leídos esa mañana.
- **Actuando el 15/01 a las 08:10–08:20** (primera alerta de correo): el pago 1 (14/01, 486.200 €) ya estaba hecho. Se habrían evitado el **pago 2 (798.150 €)**, la llamada al help desk y la toma de nvera (18/01), los 1.462 ficheros de SharePoint y la mayor parte de los mensajes leídos después.
- **Actuando el 18/01 a las 17:20** (riesgo de nvera): se habría cortado la exfiltración de SharePoint a mitad (empezó a las 17:05) y el pago 2.

## 8. Tres cambios de coste cero

1. **Destinatarios de las alertas**: un buzón compartido `seguridad@` (gratis) como destinatario de todas las directivas, reenviado a quien esté de guardia. Es lo que hizo Pablo después.
2. **Correo de Identity Protection**: activar «Notificaciones de usuarios en riesgo» y el resumen semanal hacia ese buzón (incluido en P1).
3. **Botón Notificar al buzón de seguridad**: configurar *User reported settings* para que las notificaciones de los usuarios lleguen a `seguridad@`, no solo a Microsoft.

Bonus, también gratis: revisar y descartar o confirmar los usuarios en riesgo cada semana (jortiz lleva dos meses en `atRisk`).

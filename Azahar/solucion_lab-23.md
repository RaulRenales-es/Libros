# Solución del laboratorio 23: la pared

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Una consulta por fuente

Ejemplo para los inicios de sesión (las demás siguen el mismo patrón; en el anexo C del libro están completas):

```kql
let IPS_H = dynamic(["198.51.100.44", "203.0.113.88", "2001:db8:4a1c:7::51", "2001:db8:4a1c:9::7", "2001:db8:4a1c:b::23"]);
let TL_SignIns = TodosSignIns()
| project TimestampUTC = TimeGenerated, Precision = "segundo", Cuenta = tostring(split(UserPrincipalName, "@")[0]),
          Actor = case(AppId == "3b8f6d1e-5a0c-4e27-9c71-8d2f4a6b9e03" or IPAddress == "203.0.113.91", "atacante-app", IPAddress in (IPS_H), "atacante-humano", "legitimo"),
          Evento = strcat(iff(IsInteractive, "Inicio de sesión ", "Renovación "), AppDisplayName, " → ", ResultType),
          Detalle = strcat(tostring(DeviceDetail.displayName), " ", UserAgent), IP = IPAddress,
          Fuente = iff(IsInteractive, "SignIns", "NonInteractive"), Evidencia = iff(IsInteractive, "EV-01", "EV-02"), Ref = Id, N = 1;
let TL_UAL = UALx()
| project TimestampUTC = CreationDate, Precision = "segundo", Cuenta = tostring(split(UserId, "@")[0]),
          Actor = case(ClientAppId == "3b8f6d1e-5a0c-4e27-9c71-8d2f4a6b9e03" or IP == "203.0.113.91", "atacante-app", IP in (IPS_H), "atacante-humano",
                       UserId startswith "adm-portuno" and CreationDate >= datetime(2027-01-26 15:00), "investigacion", "legitimo"),
          Evento = Operation, Detalle = tostring(AuditData.ClientInfoString), IP, Fuente = "UAL", Evidencia = "EV-05", Ref = Identity, N = 1;
// … TL_Audit (InitiatedBy.user.ipAddress), TL_Graph (AppId), TL_MT (FromIP, dominios parecidos)
```

## 2. Unión y clasificación

Criterio, en este orden: (1) **aplicación** si `AppId`/`ClientAppId`/`ApplicationId` es PDF Sync o la IP es 203.0.113.91; (2) **atacante humano** si la IP es del proxy AiTM, de la reutilización o de los proxies residenciales; (3) **atacante correo** si el remitente es un dominio parecido o el destinatario es uno de ellos; (4) **investigación** si lo ejecuta adm-portuno o faro.ir desde el 26/01 15:00; (5) el TAP de nvera lo crea un técnico de SoporteNet engañado: actor **externo**; (6) el resto, legítimo. La IP manda sobre la cuenta: la misma cuenta tiene filas de los dos lados.

| Fuente | atacante-app | atacante-correo | atacante-humano | externo (help desk engañado) | investigacion | legitimo | Total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SignIns | 3 | 0 | 143 | 0 | 0 | 25.212 | 25.358 |
| NonInteractive | 9.331 | 0 | 4.085 | 0 | 0 | 8.380 | 21.796 |
| AuditLogs | 0 | 0 | 17 | 1 | 42 | 2.211 | 2.271 |
| Graph | 41.207 | 0 | 0 | 0 | 0 | 3.712 | 44.919 |
| UAL | 2.744 | 0 | 3.843 | 0 | 51 | 14.515 | 21.153 |
| MessageTrace | 40 | 13 | 576 | 0 | 0 | 26.122 | 26.751 |

62.002 filas del atacante en total. Un matiz: los mensajes legítimos que Sergio envía al dominio parecido quedan como `atacante-correo` por el destinatario; en el informe, márcalos como **víctima**.

## 3. Fuentes humanas y externas en UTC

| Evento | Original | UTC | Precisión |
| --- | --- | --- | --- |
| Cambio de IBAN en el ERP | 13/01 10:40:18 (local) | 13/01 09:40:18 | segundo |
| Pago 1 | 14/01 12:30 (local) | 14/01 11:30 | minuto |
| Vishing al help desk | 18/01 17:40–17:51 (local) | 18/01 16:40–16:51 | minuto |
| Pago 2 | 21/01 10:15 (local) | 21/01 09:15 | minuto |
| Creación del PDF | 11/01 16:38:12+01:00 | 11/01 15:38:12 | segundo |
| Registro de los dominios | UTC | 11/01 14:52:08 y 21/01 16:07:33 | segundo |
| Llamada de Joost | 26/01 09:30 (local) | 26/01 08:30 | ±5 min |
| Inicio de la preservación | 26/01 16:20 (local) | 26/01 15:20 | minuto |
| Compromiso de Envases Ribera | diciembre de 2026 | diciembre de 2026 | mes |

Las de precisión «día» (viaje de Marta, permiso de Nicolás, recuento de Inés) van como rangos de día completo: sirven de contexto (Marta no estaba para confirmar; Inés no estaba en su puesto el 13/01, día del cambio).

## 4. Filas resumen

Aplicando la regla de ráfagas del esquema, la línea temporal del atacante y de la investigación queda en **unas 60 filas**: las 52 de la tabla de la sección 23.3 más las que añade el apartado 5. Las ráfagas grandes que se agrupan: lecturas OWA del 07/01 (214), lecturas delegadas del 11/01 (167), cada día del dispositivo (13 filas, de 7:37 a 15:54), la aplicación por cuenta y día, el phishing interno (38 + 76), la exfiltración (cuatro carpetas + repeticiones + aplicación), la contención y los 37 intentos posteriores. Cualquier número entre 50 y 70 es razonable si el criterio está escrito.

## 5. Frente a la tabla de 23.3

Eventos que **no están** en la tabla y conviene añadir:

- 13/01 09:08:44 y 20/01 08:47:19: correos de «Inés» a Sergio desde Outlook en la web con el dispositivo registrado (el del 20/01, sin borrar).
- 13/01 10:21:15: segundo mensaje de Teams («Genial, gracias!! 🙏»), justo después de que Sergio confirmara el cambio.
- 15/01 08:04–08:07: lgarcia (contraseña correcta, rechaza) y mhernandez (contraseña incorrecta) en el proxy AiTM.
- 15/01 08:30–08:32: seis intentos más contra portuno desde 203.0.113.88, todos 53000.
- 15/01 08:35:02: alerta de reenvío sospechoso (está la de 08:20 pero no esta).
- 15/01 y 16/01: búsquedas de la aplicación en el correo de Andrea (`pedido`, `Van Dijk`, `Alemania`…): preparación del segundo fraude.
- 18/01 17:20: Identity Protection marca a nvera en riesgo medio.
- 19/01 08:14:26 y 08:14:39: los dos borrados de la respuesta «Marta está de acuerdo».
- 26/01 19:26:14: el restablecimiento real de la contraseña de lgarcia (el cuaderno dice 19:08–19:20).
- 27/01 y 28/01: eDiscovery, con la descarga de B05 el 28/01 (no el 27/01 como dice el cuaderno).

Y en la tabla hay dos detalles que los datos matizan: la exfiltración del 18/01 17:05–17:58 son **1.398 ficheros distintos** por el navegador (1.412 descargas con las repeticiones) y **1.462** contando los 64 de la aplicación; y el mensaje de Teams del 20/01 dice literalmente «Sergio, que el adelanto de Van Dijk salga mañana sin falta, Marta está de acuerdo 🙏».

## 6. Las cuatro métricas

- **Permanencia**: del 07/01 08:03:51 a la primera acción de contención, 26/01 19:02:05: **19 días, 10 horas y 58 minutos**.
- **Hasta el primer pago**: del 07/01 08:03:51 al 14/01 11:30: **7 días, 3 horas y 26 minutos**.
- **Primera señal de las herramientas**: riesgo alto de inavarro a las 08:58:14: **54 minutos y 23 segundos** (55 redondeando) después del robo de la sesión.
- **Primera acción humana sobre una señal**: **ninguna**. La primera acción fue por la llamada de Joost el 26/01 a las 08:30, 19 días y 26 minutos después del robo.

## 7. Mapas de calor

Inicios de sesión correctos del **atacante humano** (proxy AiTM, reutilización y proxies residenciales), por día de la semana y franja de dos horas UTC:

| Día | 00–02 | 02–04 | 04–06 | 06–08 | 08–10 | 10–12 | 12–14 | 14–16 | 16–18 | 18–20 | 20–22 | 22–24 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lun | · | · | · | 21 | 241 | 247 | 212 | 104 | 122 | 9 | · | · |
| mar | · | · | · | 28 | 260 | 255 | 222 | 52 | · | · | · | · |
| mié | · | · | · | 8 | 155 | 140 | 162 | 61 | · | · | · | · |
| jue | · | · | · | 15 | 578 | 155 | 143 | 78 | · | · | · | · |
| vie | · | · | · | 27 | 309 | 201 | 209 | 142 | · | · | · | · |
| sáb | · | · | · | · | 18 | 15 | · | · | · | · | · | · |
| dom | · | · | · | · | · | · | · | · | · | · | · | · |

Peticiones de Graph de la **aplicación**:

| Día | 00–02 | 02–04 | 04–06 | 06–08 | 08–10 | 10–12 | 12–14 | 14–16 | 16–18 | 18–20 | 20–22 | 22–24 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lun | 514 | 516 | 523 | 519 | 530 | 555 | 510 | 522 | 540 | 726 | 595 | 632 |
| mar | 652 | 607 | 641 | 598 | 638 | 618 | 580 | 685 | 621 | 469 | 345 | 337 |
| mié | 334 | 342 | 335 | 349 | 353 | 327 | 357 | 376 | 341 | 340 | 353 | 333 |
| jue | 338 | 358 | 357 | 344 | 380 | 441 | 490 | 448 | 441 | 418 | 412 | 484 |
| vie | 450 | 461 | 424 | 545 | 498 | 491 | 514 | 508 | 528 | 505 | 488 | 489 |
| sáb | 533 | 551 | 560 | 580 | 526 | 564 | 530 | 508 | 520 | 524 | 530 | 541 |
| dom | 501 | 525 | 560 | 550 | 524 | 564 | 513 | 513 | 495 | 517 | 517 | 536 |

El humano trabaja de lunes a viernes, de 07:30 a 16:00 UTC (08:30–17:00 en España), con dos excepciones: el lunes 18/01 por la tarde (toma de nvera y exfiltración, 16:52–18:04) y una sesión de la cuenta de Andrea el sábado 16/01 por la mañana (33 renovaciones desde 2001:db8:4a1c:b::23), el mismo día de la fatiga de MFA contra lgarcia: un horario de oficina **español**, que encaja con proxies residenciales españoles y con un actor que quiere parecer un empleado. La aplicación no descansa: 24 horas, 7 días, con el mismo ritmo de madrugada que a mediodía.

## 8. Diagrama de calles (diez eventos)

Cuatro calles: **Atacante** · **Aplicación** · **Citrimed** · **Externos**.

```
Atacante  | 07/01 08:03 AiTM ── 08:09 reutiliza ── 09:31 registra DESKTOP ── 11/01 lee buzón de Marta ─────────── 15/01 phishing interno ─ 18/01 vishing + exfiltración
Aplicación|                     07/01 09:18 consentimiento ── lee 24/7 ── 12/01 10:22 «Marta lo ha validado» ──────────────────────────────────────────────
Citrimed  |                                                                13/01 09:40 Sergio cambia el IBAN ── 14/01 pago 1 ─── 21/01 pago 2 ── 26/01 19:02 contención
Externos  |                     11/01 14:52 dominio parecido ── 12/01 09:41 correo «Joost» ──────────────────────────────────── 26/01 08:30 llama el Joost real
```

Para la dirección, una sola página: estas cuatro calles, los diez hitos y tres cifras grandes (19 días dentro, 1.284.350 € pagados, 0 alertas atendidas).

# Solución del laboratorio 5: la vida normal de Inés y la línea que no encaja

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


El volcado de Inés tiene **306 inicios de sesión interactivos**. Para describir su vida normal, filtra primero lo que ya sabes que es suyo (sede, su casa y su red móvil) y deja el resto para después.

## 1. La vida normal de Inés

| IP | Registros | Qué es |
| --- | --- | --- |
| `192.0.2.10` | 162 | sede (AS64496, ubicación con nombre) |
| `192.0.2.77` | 25 | casa de Inés (AS64498, viernes de teletrabajo) |
| `2001:db8:5100:3b6::f1` | 1 | red móvil (AS64497) |
| `2001:db8:5100:37d::4b` | 1 | red móvil (AS64497) |
| `2001:db8:5200:3cc::b2` | 1 | red móvil (AS64497) |
| `2001:db8:5300:22f::a8` | 1 | red móvil (AS64497) |

- **Dispositivos:** el portátil corporativo `CIT-FIN-L014` (unido a Entra ID, gestionado y conforme) en 187 registros y su teléfono `SM-A546B` (Android, registrado y conforme) en 16.
- **Sistemas y navegadores:** Windows con Edge 131, el agente de Outlook de escritorio, Teams y el proveedor de autenticación de Windows (WAM); Android con Outlook para móvil.
- **Aplicaciones:** Windows Sign In (64), Microsoft Office (38), Microsoft Teams (38), ERP Citrimed (AgroGestión) (31), Microsoft Outlook (móvil) (16), OfficeHome (16).
- **Horario:** con el portátil, entre las 06:40 y las 13:44 UTC (de 07:40 a 14:44 en Murcia), de lunes a viernes; los viernes desde casa (25 registros, todos en viernes). El móvil, alguna vez por la tarde y el fin de semana.

## 2. `incomingTokenType`

275 de 306 registros (90 %) llevan `primaryRefreshToken`. Si cuentas solo los legítimos, 181 de 203 (89 %). Significa que el inicio de sesión se hizo con el **token de actualización principal** de un dispositivo Windows unido o registrado: el usuario ya había demostrado su identidad al desbloquear el equipo y el PRT, con su reclamación de MFA, satisface la autenticación sin pedir nada. Es la huella de un portátil corporativo. Ojo: la diferencia entre los dos porcentajes la ponen los 94 inicios de sesión de `DESKTOP-K7Q2MV9`, que también llevan PRT. Lo verás en el capítulo 10.

## 3. La transacción del 7 de enero

```
jq '[.[] | select(.correlationId=="5c9e0a7b-21d4-4f83-8e16-b37a90d2c4f1") | {t:.createdDateTime, e:.status.errorCode, ip:.ipAddress, s:.sessionId, d:[.authenticationDetails[].authenticationMethod]}]' L05_EV01_SignIns_inavarro.json
```

| Hora UTC | Código | Qué significa |
| --- | --- | --- |
| 08:03:38 | 50074 | Contraseña correcta; Entra ID exige el segundo factor (CA01: Inés está fuera de la sede) |
| 08:03:51 | 0 | Inés aprueba la notificación de Authenticator con el número. Inicio de sesión completo. Nace la sesión `a7f3c2e1-58b4-4d0a-9e6f-1c2d3b4a5f60` |
| 08:03:55 | 50140 | Interrupción «¿Mantener la sesión iniciada?»; se responde que sí. La cookie persistente queda en manos del proxy |

Los tres comparten `correlationId` `5c9e0a7b-21d4-4f83-8e16-b37a90d2c4f1`, IP 198.51.100.44 (AS64501, HostFlex B.V., Ámsterdam), aplicación OfficeHome y el agente de usuario del Edge de Inés.

## 4. Diferencias con un inicio de sesión normal

1. **IP y red:** 198.51.100.44, alojamiento en los Países Bajos, frente a la sede o su casa en Murcia.
2. **Sin dispositivo:** `deviceDetail.deviceId` vacío, no gestionado, no conforme. Sus inicios de sesión normales llevan `CIT-FIN-L014`.
3. **Sin PRT:** `incomingTokenType` = `none`; autenticación completa con contraseña y notificación, cuando lo normal es «satisfecho por la reclamación del token».
4. **Ubicación:** Ámsterdam (NL). La notificación de Authenticator también mostraba Ámsterdam.
5. **CA05** en `reportOnlyFailure`: la directiva en modo solo informe habría bloqueado este inicio de sesión.
6. **Aplicación:** OfficeHome desde el navegador, a las 08:03, cuando su día siempre empieza con `Windows Sign In`.

## 5. ¿Por qué el agente de usuario es el de Inés?

Porque el proxy AiTM no es un navegador: reenvía, en tiempo real, las peticiones del navegador de Inés a Microsoft y las respuestas de Microsoft a Inés. Las cabeceras HTTP, incluido el `User-Agent`, son las del Edge de Inés. La IP, en cambio, es la del proxy, porque es él quien abre la conexión con Microsoft. El agente de usuario del atacante aparece después, cuando reutiliza la cookie desde su propia máquina (capítulo 6).

## 6. Otras cuentas desde 198.51.100.44

| Hora UTC | Cuenta | Código |
| --- | --- | --- |
| 15/01 07:58:02 | asoto@citrimed.example | 50074 |
| 15/01 07:58:14 | asoto@citrimed.example | 0 |
| 15/01 07:58:19 | asoto@citrimed.example | 50140 |
| 15/01 08:01:22 | portuno@citrimed.example | 50074 |
| 15/01 08:01:40 | portuno@citrimed.example | 53000 |
| 15/01 08:04:47 | lgarcia@citrimed.example | 50074 |
| 15/01 08:05:31 | lgarcia@citrimed.example | 500121 |
| 15/01 08:07:12 | mhernandez@citrimed.example | 50126 |

Cuatro cuentas más, todas el 15 de enero entre las 07:58 y las 08:07: los clics del phishing interno enviado desde el buzón de Inés.

## 7. Qué hizo cada persona

| Cuenta | Códigos | Interpretación |
| --- | --- | --- |
| asoto | 50074, 0, 50140 | Contraseña correcta, aprobó la notificación y aceptó mantener la sesión: **sesión robada**, igual que Inés |
| portuno | 50074, 53000 | Contraseña correcta, aprobó la MFA, pero CA03 exigía dispositivo conforme y el proxy no puede aportarlo. **Contraseña comprometida, sesión no emitida** |
| lgarcia | 50074, 500121 | Contraseña correcta, pero **rechazó la notificación**. Contraseña comprometida, sin sesión |
| mhernandez | 50126 | Escribió una contraseña incorrecta y no siguió. Sin compromiso conocido |

Conclusión: tras el 15 de enero, la investigación debe tratar como comprometidas las contraseñas de asoto, portuno y lgarcia, y la sesión de asoto como robada.

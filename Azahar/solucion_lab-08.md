# Solución del laboratorio 8: leer el acceso condicional

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Las directivas

| Directiva | Estado el 26/01 18:40 | Aplica a | Excluye | Exige |
| --- | --- | --- | --- | --- |
| CA01 - MFA fuera de la sede | Activada | Todos los usuarios | Cuenta de emergencia, 4 cuentas de servicio (`escaner`, `backup`, `fichajes`, `erp-integracion`) y la ubicación «Sede Molina de Segura» (192.0.2.10/32, de confianza) | MFA |
| CA02 - Bloquear autenticacion heredada | Activada | Todos | Emergencia | Bloqueo de Exchange ActiveSync y «otros clientes» |
| CA03 - Sistemas y admins - dispositivo conforme | Activada | Grupo Sistemas y ocho roles de administración | Emergencia y, desde el 26/01 16:12:40, `faro.ir` | Dispositivo conforme |
| CA04 - Bloquear paises de alto riesgo | Activada | Todos | Emergencia | Bloqueo desde la ubicación «Paises de alto riesgo» (KP, IR, RU, BY, SY, CU) |
| CA05 - Finanzas - dispositivo conforme (solo informe) | **Solo informe** (`enabledForReportingButNotEnforced`) | Grupo Finanzas (12 personas) | — | Dispositivo conforme |

CA04 no incluye ni los Países Bajos ni Alemania: no podía frenar este ataque.

## 2. Inicios de sesión desde 198.51.100.44

| Hora UTC | Cuenta | Código | CA01 | CA02 | CA03 | CA04 | CA05 | Global |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 07/01 08:03:38 | inavarro | 50074 | failure | notApplied | notApplied | notApplied | reportOnlyFailure | failure |
| 07/01 08:03:51 | inavarro | 0 | success | notApplied | notApplied | notApplied | reportOnlyFailure | success |
| 07/01 08:03:55 | inavarro | 50140 | success | notApplied | notApplied | notApplied | reportOnlyFailure | success |
| 15/01 07:58:02 | asoto | 50074 | failure | notApplied | notApplied | notApplied | reportOnlyNotApplied | failure |
| 15/01 07:58:14 | asoto | 0 | success | notApplied | notApplied | notApplied | reportOnlyNotApplied | success |
| 15/01 07:58:19 | asoto | 50140 | success | notApplied | notApplied | notApplied | reportOnlyNotApplied | success |
| 15/01 08:01:22 | portuno | 50074 | failure | notApplied | failure | notApplied | reportOnlyNotApplied | failure |
| 15/01 08:01:40 | portuno | 53000 | success | notApplied | failure | notApplied | reportOnlyNotApplied | failure |
| 15/01 08:04:47 | lgarcia | 50074 | failure | notApplied | notApplied | notApplied | reportOnlyNotApplied | failure |
| 15/01 08:05:31 | lgarcia | 500121 | failure | notApplied | notApplied | notApplied | reportOnlyNotApplied | failure |
| 15/01 08:07:12 | mhernandez | 50126 | notApplied | notApplied | notApplied | notApplied | reportOnlyNotApplied | notApplied |

Lectura: en los registros 50074 la MFA todavía no se ha completado; en los 0 y 50140, CA01 tiene éxito porque la víctima aprobó la notificación a través del proxy. La única directiva que bloquea es **CA03** con Pablo (`failure` → 53000). CA05 marca `reportOnlyFailure` en los de Inés, que es de Finanzas, y `reportOnlyNotApplied` en el resto.

**Contraseñas comprometidas**: todas las que superaron la primera autenticación a través del proxy. **inavarro, asoto, portuno y lgarcia** (50074 seguido de 0, 53000 o 500121). Un 53000 significa contraseña correcta y MFA completada: solo faltaba el dispositivo. La de **mhernandez** no (50126, contraseña incorrecta).

## 3. Pablo después del primer bloqueo

| Hora UTC | Aplicación | IP | Código | CA03 |
| --- | --- | --- | --- | --- |
| 08:30:09 | Azure Portal | 203.0.113.88 | 53000 | failure |
| 08:30:28 | Azure Portal | 203.0.113.88 | 53000 | failure |
| 08:30:52 | Microsoft Exchange REST API Based Powershell | 203.0.113.88 | 53000 | failure |
| 08:31:20 | One Outlook Web | 203.0.113.88 | 53000 | failure |
| 08:31:40 | Microsoft Teams Web Client | 203.0.113.88 | 53000 | failure |
| 08:32:04 | Microsoft Teams Web Client | 203.0.113.88 | 53000 | failure |

Seis intentos a partir de las 08:30 desde **203.0.113.88** (la IP de reutilización), con la contraseña capturada: **Azure Portal** (dos veces), **Exchange Online PowerShell**, **Outlook en la web** y **Teams** (dos veces). El atacante buscaba un acceso administrativo o, al menos, el correo del responsable de sistemas. **Todos 53000**: ningún acceso. El resto del día de Pablo es normal: su portátil conforme desde la sede.

## 4. CA05

`Add conditional access policy` el **03/11/2026 a las 11:24:17**, por `adm-portuno@citrimed.example` desde la sede, con `state = enabledForReportingButNotEnforced`. No hay ninguna modificación posterior hasta la contención: el **26/01 a las 20:20:14** pasa a `enabled` (paso 11). La única otra modificación del periodo es la de CA04 del 19/08/2026 (se añadieron SY y CU a los países bloqueados).

> Nota: la tabla de exclusiones del capítulo 8 atribuye CA05 a SoporteNet. La auditoría la atribuye a `adm-portuno`, lo que coincide con lo que se cuenta en el apartado 8.3 («Pablo la había creado en noviembre») y con los roles GDAP de SoporteNet, que no permiten crear directivas.

## 5. Lo que habría bloqueado CA05

```
SigninLogs
| mv-expand p = ConditionalAccessPolicies
| where p.displayName startswith "CA05" and p.result == "reportOnlyFailure" and ResultType == 0
| summarize count() by UserPrincipalName, IPAddress, tostring(DeviceDetail.displayName)
```

En el volcado de Finanzas (interactivos, del 1 al 26 de enero hasta las 19:00), **244 inicios de sesión correctos** habrían sido bloqueados:

- **101 maliciosos**: 93 del dispositivo registrado DESKTOP-K7Q2MV9, 4 del TAP de nvera y su sesión, 3 de la sesión robada (203.0.113.88), 1 del robo AiTM. Faltan aquí los no interactivos de la sesión robada y los 9.312 de la aplicación, que también llevan `reportOnlyFailure` (no tienen dispositivo).
- **143 legítimos** de **6 personas**: mrobles (31), efuster (29), bcampillo (27), jortiz (25), rmartinez (22), nvera (9). Todos son Teams desde sus ordenadores personales de casa, registrados pero no conformes, por la tarde.

La comparación de Rafael Gil: 143 molestias contra un millón doscientos mil euros.

## 6. La exclusión de `faro.ir`

`Update conditional access policy` sobre CA03, el **26/01/2027 a las 16:12:40**, por `adm-portuno` desde 192.0.2.10. En `modifiedProperties`:

- `oldValue`: `excludeUsers` = `["emergencia@citrimed.example"]`
- `newValue`: `excludeUsers` = `["emergencia@citrimed.example", "faro.ir@citrimed.example"]`

Coincide con el cuaderno (16:12:40, Pablo, a petición de Clara). El cuaderno añade «limitada a la IP de la sede»: en la directiva no hay una condición de ubicación nueva, así que esa limitación no está en CA03. Lo que la hace efectiva es que el resto de directivas siguen aplicándose a `faro.ir` (CA01 le pediría MFA fuera de la sede). Anótalo como matiz. En la misma auditoría verás los cambios de la contención (20:05 a 20:40) y, el 05/02, debería aparecer la reversión (fuera del periodo del volcado).

## 7. Dos cambios con mínimo impacto

1. **Activar CA05** después de dar a las seis personas de Finanzas una alternativa (Teams en el navegador con una directiva de sesión que impida descargas desde equipos no gestionados, o un portátil de la empresa). Habría bloqueado el robo, la sesión robada y el dispositivo registrado, y solo habría molestado a 143 inicios de sesión de seis personas.
2. **Proteger el registro de métodos y de dispositivos** con una directiva sobre las acciones de usuario «Registrar información de seguridad» y «Registrar o unir dispositivos» que exija la sede o un dispositivo conforme (CA07). Impacto casi nulo: se registra un método o un dispositivo pocas veces al año. Habría impedido el «iPhone 14» y `DESKTOP-K7Q2MV9`.

Otras opciones válidas: MFA resistente al phishing (intensidad de autenticación) para Finanzas y Dirección; protección de tokens; frecuencia de inicio de sesión corta fuera de dispositivos gestionados.

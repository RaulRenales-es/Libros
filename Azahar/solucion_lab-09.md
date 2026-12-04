# Solución del laboratorio 9: la auditoría de Entra ID y el help desk

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Recuento

```
AuditLogs | summarize n=count() by LoggedByService | order by n desc
AuditLogs | summarize n=count() by OperationName | top 5 by n
```

El volcado tiene **1.088 eventos**. Por servicio:

| Servicio | Eventos |
| --- | --- |
| Core Directory | 805 |
| Self-service Password Management | 203 |
| Authentication Methods | 68 |
| Device Registration Service | 7 |
| Conditional Access | 5 |

Las cinco actividades más frecuentes:

| Actividad | Eventos |
| --- | --- |
| Update user | 276 |
| Update device | 261 |
| Self-service password reset flow activity progress | 137 |
| Change user password | 89 |
| Reset password (self-service) | 66 |

Son ruido de fondo: actualizaciones de atributos que hacen los propios servicios de Microsoft, cambios de conformidad que escribe Intune en los dispositivos, el autoservicio de contraseñas y la sincronización de grupos de Teams. Lo importante está en las actividades raras, no en las frecuentes.

## 2. El TAP de nvera

`Admin registered security info`, 18/01 16:47:31 UTC, servicio Authentication Methods. En `additionalDetails`:

- `Method`: Temporary Access Pass
- `MethodDetail`: `Lifetime: 60 minutes; IsUsableOnce: True; StartDateTime: 2027-01-18T16:47:31Z`
- `Ticket`: SNL-27318

**Duración 60 minutos, de un solo uso, válido desde las 16:47:31 UTC** (hasta las 17:47:31).

## 3. Cómo se sabe que fue un técnico del proveedor

En `initiatedBy.user`: `userPrincipalName` = `ralcaraz@soportenetlevante.example`, **`homeTenantId` = `5b1d7c3e-90a2-4f81-b6d4-3e2c71a9f0d5`** y `homeTenantName` = SoporteNet Levante S.L. (distinto del tenant de Citrimed), e `ipAddress` = 192.0.2.200. En el UAL, el mismo evento lleva `ActorContextId` = el tenant de SoporteNet. No hay ninguna cuenta `ralcaraz` en el directorio de Citrimed: actúa por GDAP.

Su inicio de sesión lo confirma: 18/01 16:45:58 UTC en **Azure Portal**, desde **192.0.2.200** (AS64500, SoporteNet Levante Fibra, Valencia), con `crossTenantAccessType` = **`serviceProvider`**, `homeTenantId` de SoporteNet y la MFA satisfecha «por una reclamación del proveedor externo» (su propio tenant). Un técnico legítimo, desde su oficina, con su MFA. La herramienta, no el atacante.

## 4. Secuencia del 18 de enero

| Hora UTC | Evento | Fuente |
| --- | --- | --- |
| 16:41 | Ticket abierto por la llamada | Ticket |
| 16:45:58 | Inicio de sesión de ralcaraz por GDAP | Inicios de sesión |
| 16:47:31 | `Admin registered security info` (TAP) | Auditoría |
| 16:52:10 | Inicio de sesión interactivo de nvera en My Signins (Microsoft Graph) desde 2001:db8:4a1c:9::7, con el **Temporary Access Pass** | Inicios de sesión |
| 16:53:13 | `User started security info registration` | Auditoría |
| 16:53:44 | `User registered security info` («iPhone 14») | Auditoría |
| 17:04:49 | Inicio de sesión interactivo de nvera en OfficeHome (OfficeHome) desde 2001:db8:4a1c:9::7 | Inicios de sesión |
| 17:05:03 | Inicio de sesión interactivo de nvera en OfficeHome (Office 365 SharePoint Online) desde 2001:db8:4a1c:9::7 | Inicios de sesión |
| 17:05:12 | Primer acceso al sitio «Finanzas» (`PageViewed`) | UAL (laboratorio 18) |

## 5. Los mismos eventos en el UAL

```
import pandas as pd, json
u = pd.read_csv('L09_EV05_UAL_AzureActiveDirectory.csv'); u['ad'] = u.AuditData.map(json.loads)
u[u.Operations.str.contains('security info')]
```

Diferencias:

- **Nombres**: en el UAL la operación termina en punto (`Admin registered security info.`, `Update StsRefreshTokenValidFrom Timestamp.`).
- **Hora**: `CreationDate` llega con unos segundos de retraso respecto a `activityDateTime`.
- **Actor**: en vez de `initiatedBy`, una lista `Actor` con el identificador y el UPN, y **`ActorContextId`** con el tenant de origen del actor (aquí, SoporteNet). `ActorIpAddress` en lugar de `initiatedBy.user.ipAddress`.
- **Destino**: lista `Target` con tipos numéricos y `ObjectId`.
- **Detalles**: `ModifiedProperties` y `ExtendedProperties` (donde va `additionalDetails` como texto JSON). `InterSystemsId` es el `correlationId`.
- **Cobertura**: el UAL no incluye los eventos de progreso del autoservicio de contraseñas, y conserva 180 días frente a los 30 de la auditoría de Entra.

## 6. Acciones de SoporteNet en enero

**29 acciones** de cuentas del tenant de SoporteNet entre el 1 y el 27 de enero:

| Actividad | Eventos |
| --- | --- |
| Reset user password | 17 |
| Update user | 4 |
| Add user | 3 |
| Delete user | 2 |
| Change user license | 1 |
| Restore user | 1 |
| Admin registered security info | 1 |

Todas llevan número de ticket en `additionalDetails` y proceden de 192.0.2.200. Los destinatarios son empleados que estaban trabajando con normalidad. Salvo el TAP de nvera, **ninguna es sospechosa**. La rareza del TAP no está en el evento en sí (SoporteNet crea TAP para altas nuevas), sino en el contexto: un empleado de baja, un móvil «nuevo» y un registro desde un proxy residencial cinco minutos después.

## 7. `Update StsRefreshTokenValidFrom Timestamp` del 26/01

| Hora UTC | Cuenta | Iniciado por |
| --- | --- | --- |
| 26/01 19:05:11 | inavarro@citrimed.example | adm-portuno@citrimed.example |
| 26/01 19:05:25 | asoto@citrimed.example | adm-portuno@citrimed.example |
| 26/01 19:05:39 | nvera@citrimed.example | adm-portuno@citrimed.example |

Son la **revocación de sesiones** de la contención (paso 2, 19:05): `Revoke-MgUserSignInSession` o «Revocar sesiones» en el portal fija la propiedad `StsRefreshTokensValidFrom` a la hora actual, y todo token de actualización emitido antes deja de valer. En `modifiedProperties` verás el valor anterior y el nuevo.

## 8. Tres cambios en el help desk

1. **Devolución de llamada** al número del empleado que conste en la ficha de RR. HH. (no al que llama) antes de cualquier cambio de MFA o TAP.
2. **Aprobación del responsable** (en este caso, Marta Robles) por un canal distinto, y verificación por videollamada con documento de identidad para usuarios con acceso a datos financieros.
3. **TAP solo para altas nuevas o en persona**, con duración mínima, de un solo uso y con una directiva que limite el uso del TAP a la sede o a un dispositivo conforme. Además, comprobar el estado del empleado (una baja de paternidad era una bandera roja) y usar preguntas que no estén en el correo: nada de número de empleado ni extensión, que aparecen en la lista de extensiones y en las nóminas.

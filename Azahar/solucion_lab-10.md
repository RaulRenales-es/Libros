# Solución del laboratorio 10: el dispositivo fantasma

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Inventario

| Confianza | Sistema | Gestión | Conformidad | Dispositivos |
| --- | --- | --- | --- | --- |
| AzureAd | Windows | gestionado | conforme | 310 |
| Workplace | Android | gestionado | conforme | 86 |
| Workplace | Windows | no gestionado | no conforme | 41 |
| Workplace | iOS | gestionado | conforme | 93 |

Total: **530**. `AzureAd` son los portátiles corporativos unidos a Entra ID (uno por persona de oficina); `Workplace` son los dispositivos **registrados**: los móviles con Intune (gestionados y conformes) y los Windows personales.

## 2. Los Windows registrados no gestionados

Hay **41**: 40 ordenadores de casa con nombres que ha puesto su dueño (`PC-Casa-…`, `HP-Pavilion-…`, `Portatil-Salon-…`), registrados entre 2023 y 2025 al instalar Teams con la cuenta del trabajo, cada uno con un propietario distinto. Y **`DESKTOP-K7Q2MV9`**:

- Nombre por defecto de Windows (`DESKTOP-` + siete caracteres), el que tiene un equipo recién instalado o una máquina virtual.
- Registrado el **07/01/2027 a las 09:31:12**, durante la sesión robada, mientras su supuesta dueña estaba trabajando en la sede con su portátil corporativo.
- Windows 10 22H2 (`10.0.19045.5247`), cuando todos los equipos de Citrimed son Windows 11.
- Propietaria registrada: `inavarro`, que ya tiene portátil corporativo y móvil.
- `approximateLastSignInDateTime` = 26/01 14:20: en uso hasta el mismo día del descubrimiento.

## 3. El registro en la auditoría

| Hora UTC | Servicio | Actividad | Iniciado por | IP | correlationId |
| --- | --- | --- | --- | --- | --- |
| 07/01 09:31:12.402 | Device Registration Service | Register device | inavarro@citrimed.example | 203.0.113.88 | `acfc8728…` |
| 07/01 09:31:12.871 | Core Directory | Add device | inavarro@citrimed.example | 203.0.113.88 | `acfc8728…` |
| 07/01 09:31:13.590 | Core Directory | Add registered owner to device | inavarro@citrimed.example | 203.0.113.88 | `acfc8728…` |
| 07/01 09:31:14.118 | Core Directory | Add registered users to device | inavarro@citrimed.example | 203.0.113.88 | `acfc8728…` |
| 26/01 19:46:31.000 | Core Directory | Update device | adm-portuno@citrimed.example | 192.0.2.10 | `103c243d…` |

Los cuatro primeros comparten `correlationId`: son una sola operación de registro (*Workplace join*) vista por dos servicios. El quinto es la contención.

## 4. El token para el registro

El no interactivo de las **09:31:05** del 07/01: aplicación **Microsoft Authentication Broker**, recurso **Device Registration Service**, desde 203.0.113.88 y con el `sessionId` **`a7f3c2e1-58b4-4d0a-9e6f-1c2d3b4a5f60`**. Siete segundos después empieza el registro. Está en el volcado del laboratorio 6.

## 5. Uso del dispositivo

- **Primer uso:** 08/01 07:52:14 UTC. **Último:** 26/01 14:20:00 UTC.
- **3.418 inicios de sesión correctos** (93 interactivos y 3325 no interactivos) en **13 días**: 08/01, 11/01, 12/01, 13/01, 14/01, 15/01, 18/01, 19/01, 20/01, 21/01, 22/01, 25/01, 26/01. Todos laborables.
- **IP:** `2001:db8:4a1c:7::51` (1577), `2001:db8:4a1c:9::7` (1052), `2001:db8:4a1c:b::23` (789), las tres de AS64510 RedVega Telecom. Una por día. Nunca la sede ni la casa de Inés.
- **Aplicaciones:** One Outlook Web (2113), OfficeHome (827), Microsoft Teams Web Client (465), Windows Sign In (13).
- **Franja:** de 07:37 a 15:54 UTC: horario de oficina español, el mismo de Inés.

## 6. `incomingTokenType`

**`primaryRefreshToken`** en todos. El atacante tiene en su equipo el PRT emitido para `DESKTOP-K7Q2MV9`: cada inicio de sesión se satisface con la reclamación del token (primer factor y MFA), sin contraseña ni notificación. Cambiar la contraseña de Inés no lo habría expulsado: el PRT sigue siendo válido hasta que se revocan las sesiones o se deshabilita el dispositivo.

## 7. Acceso condicional

| Directiva | Resultado |
| --- | --- |
| CA01 | success |
| CA02 | notApplied |
| CA03 | notApplied |
| CA04 | notApplied |
| CA05 | reportOnlyFailure |

CA01 tiene éxito porque el PRT lleva la reclamación de MFA; CA05, en solo informe, habría bloqueado todos (`reportOnlyFailure`: el dispositivo no es conforme). Ninguna otra directiva le afectaba.

## 8. Deshabilitación

`Update device` con `AccountEnabled` de `true` a `false` el **26/01 a las 19:46:31**, por `adm-portuno` desde la sede (paso 8). Después hay **3 intentos** con el dispositivo, todos fallidos con **135011** («Device used during the authentication is disabled»): 26/01 22:15:08, 26/01 22:16:41, 26/01 22:44:20. Ningún inicio de sesión correcto posterior. El objeto sigue en el directorio, sin borrar, con todos sus atributos.

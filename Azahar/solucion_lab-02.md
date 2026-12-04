# Solución del laboratorio 2: el inventario del tenant

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Usuarios

```
jq 'length' L02_EV06_usuarios.json
jq '[.[] | select(.userType=="Guest")] | length' L02_EV06_usuarios.json
jq '[.[] | select(.accountEnabled==false)] | length' L02_EV06_usuarios.json
```

- **686 objetos de usuario.** Incluyen las 640 personas con licencia (310 E3 y 330 F3), cuentas de administración, de emergencia, de servicio, buzones compartidos y de sala, invitados y la cuenta de investigación `faro.ir`.
- **5 invitados** (asesoría fiscal, auditor, consultor del ERP, Van Dijk y un cliente). Los técnicos de SoporteNet **no** son invitados: entran por GDAP con su identidad de su propio tenant.
- **33 cuentas bloqueadas:** 12 buzones compartidos y de sala (lo normal: no inician sesión) y 21 bajas de temporada sin licencia.

## 2. Roles privilegiados

| Rol | Cuenta | Asignado |
| --- | --- | --- |
| Billing Administrator | `amoreno@citrimed.example` | 2024-09-10 |
| Exchange Administrator | `adm-portuno@citrimed.example` | 2023-02-01 |
| Global Administrator | `adm-portuno@citrimed.example` | 2023-02-01 |
| Global Administrator | `emergencia@citrimed.example` | 2023-02-01 |
| Global Administrator | `admin@citrimed.onmicrosoft.example` | 2022-03-14 |
| Global Reader | `faro.ir@citrimed.example` | 2027-01-26 |
| Global Reader | `vlara@citrimed.example` | 2024-09-10 |
| Helpdesk Administrator | `jmarin@citrimed.example` | 2024-09-10 |
| Helpdesk Administrator | `ccanovas@citrimed.example` | 2024-09-10 |
| Intune Administrator | `jmarin@citrimed.example` | 2024-09-10 |
| Security Reader | `faro.ir@citrimed.example` | 2027-01-26 |
| Teams Administrator | `ccanovas@citrimed.example` | 2024-09-10 |
| User Administrator | `jmarin@citrimed.example` | 2024-09-10 |
| User Administrator | `ccanovas@citrimed.example` | 2024-09-10 |

Además, en Purview, `faro.ir` tiene **View-Only Audit Logs** y `adm-portuno` **Compliance Administrator**.

Cuentas discutibles:

- `admin@citrimed.onmicrosoft.example`, **administrador global** creado con el tenant en 2022 y sin uso desde entonces. Es la cuenta que se debe eliminar o, como mínimo, proteger con una llave FIDO2 y vigilar.
- `vlara` (jurídico) con **Global Reader**: lectura de toda la configuración para una persona que no administra nada. Sobra, salvo que se justifique.
- Tres administradores globales es razonable (dos operativos y uno de emergencia), pero solo `adm-portuno` es una cuenta de trabajo. Ninguno tiene buzón: lo verás en el laboratorio 20.

## 3. GDAP

SoporteNet Levante (tenant `5b1d7c3e-90a2-4f81-b6d4-3e2c71a9f0d5`) tiene una relación activa desde el 04/06/2025 hasta el 04/06/2027 con **Helpdesk Administrator** y **Authentication Administrator**, asignados a su grupo de técnicos del help desk.

Sobre los métodos de autenticación, **Authentication Administrator** permite ver, añadir, eliminar y restablecer los métodos de los usuarios sin roles de administración: puede exigir que vuelvan a registrar la MFA, borrar un Authenticator y **crear un Temporary Access Pass**. Helpdesk Administrator permite restablecer contraseñas e invalidar sesiones de usuarios no administradores. Es decir: el help desk puede, por teléfono, dar a cualquiera un acceso completo a la cuenta de cualquier empleado sin privilegios. Lo verás en el capítulo 9.

## 4. Aplicaciones empresariales

```
jq 'group_by(.appOwnerOrganizationId) | map({tenant: .[0].appOwnerOrganizationId, n: length})' L02_EV06_service_principals.json
```

- **25 de Microsoft** (propietario `f8cdef31-a31e-4b4a-93e4-5f571e91255a`).
- **1 propia** (el ERP, propietario el tenant de Citrimed).
- **67 de terceros.**

El tenant real tiene muchas más entidades de servicio de Microsoft: el volcado del laboratorio incluye solo las que aparecen en los registros del caso.

## 5. Editores no verificados

2 aplicaciones de terceros sin editor verificado:

| Aplicación | appId | Tenant propietario | Creada en Citrimed |
| --- | --- | --- | --- |
| SmartCalendar Sync | `edb1e6ce-ac10-aa08-8347-80243d0bd121` | `fe3ab8ac-a6e3-881a-9943-f8d01f1ee87b` | 2025-04-09T08:47:00Z |
| PDF Sync Assistant | `3b8f6d1e-5a0c-4e27-9c71-8d2f4a6b9e03` | `9e4c2a71-d3b8-4f05-8a1e-6c7b2d9f4e30` | 2027-01-07T09:18:05Z |

La primera es una extensión de calendario que autorizó una comercial en 2025, sin permisos de correo. La segunda, **PDF Sync Assistant**, se creó en el tenant el 07/01/2027 a las 09:18:05, la misma mañana del robo de la sesión, y su dirección de respuesta apunta a `pdfsync-app.example`. Es la candidata evidente para el capítulo 11.

## 6. Consentimiento de usuario

`defaultUserRolePermissions.permissionGrantPoliciesAssigned` contiene `ManagePermissionGrantsForSelf.microsoft-user-default-legacy`: **cualquier usuario puede consentir cualquier permiso delegado de cualquier aplicación, de cualquier editor**. Es la configuración heredada. Además, `adminConsentRequestPolicy.isEnabled` es `false`: no hay flujo de aprobación. Lo recomendable sería `microsoft-user-default-low` (solo editores verificados y permisos de bajo riesgo) con el flujo de solicitud al administrador activado.

## 7. Ficha del tenant

- Tenant `citrimed.example`, ID `7d3e9a10-4c2b-4f6e-9a51-2b8c0e7f1a44`. Solo nube.
- 310 Microsoft 365 E3 y 330 Microsoft 365 F3: Entra ID P1 y Audit Standard. Sin P2, sin Defender para Office 365, sin Audit Premium.
- 686 usuarios: 5 invitados y 33 bloqueados.
- Tres administradores globales (`adm-portuno`, `emergencia`, `admin@citrimed.onmicrosoft.example` sin uso desde 2022).
- GDAP con SoporteNet Levante: Helpdesk Administrator y Authentication Administrator, hasta 06/2027.
- 67 aplicaciones de terceros, 2 sin editor verificado (una creada el 07/01/2027).
- Consentimiento de usuario: configuración heredada, permitido para todas las aplicaciones.
- Cuenta de investigación `faro.ir` creada el 26/01/2027 15:11 UTC con Global Reader y Security Reader.

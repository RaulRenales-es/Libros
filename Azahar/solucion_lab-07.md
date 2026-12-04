# Solución del laboratorio 7: los métodos de autenticación

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Usuarios con más de un Authenticator

```
jq -r '.[] | select([.methods[] | select(."@odata.type"|test("microsoftAuthenticator"))] | length > 1) | .userPrincipalName' L07_EV06_metodos_todos.json
```

| Usuario | Authenticator | Instancias (fecha de creación) | Más reciente |
| --- | --- | --- | --- |
| inavarro@citrimed.example | 2 | SM-A546B (2024-03-12), iPhone 14 (2027-01-07) | **iPhone 14**, 2027-01-07 09:02:44 |
| nvera@citrimed.example | 2 | Pixel 8 (2023-10-04), iPhone 14 (2027-01-18) | **iPhone 14**, 2027-01-18 16:53:44 |
| asoto@citrimed.example | 2 | Redmi Note 13 (2023-06-11), iPhone 14 (2027-01-15) | **iPhone 14**, 2027-01-15 08:11:30 |
| ealcaraz@citrimed.example | 2 | iPhone 11 (2023-04-17), iPhone 13 (2027-01-13) | **iPhone 13**, 2027-01-13 09:25:01 |
| ljimenez@citrimed.example | 2 | SM-A325F (2023-04-17), iPhone 15 (2026-12-10) | **iPhone 15**, 2026-12-10 09:24:59 |
| bcampillop@citrimed.example | 2 | SM-A325F (2023-04-17), SM-S921B (2027-01-20) | **SM-S921B**, 2027-01-20 09:51:14 |
| lmateom@citrimed.example | 2 | iPhone 11 (2023-04-17), SM-A346B (2026-12-17) | **SM-A346B**, 2026-12-17 11:50:55 |

Tres de las 7 cuentas tienen como método más reciente un **«iPhone 14»** creado en enero: inavarro, asoto y nvera. Las otras 4 son personas que cambiaron de móvil en diciembre o enero desde la sede o su red móvil y no borraron el antiguo: higiene, no incidente.

## 2. El «iPhone 14» de inavarro

| Hora UTC | Actividad | IP | correlationId |
| --- | --- | --- | --- |
| 07/01 09:02:13 | User started security info registration | 203.0.113.88 | `0acad310…` |
| 07/01 09:02:44 | User registered security info | 203.0.113.88 | `0acad310…` |

Inicio (`User started security info registration`) a las 09:02:13 y fin (`User registered security info`) a las **09:02:44**, desde **203.0.113.88**, con el agente Chrome 131 en Linux. El inicio de sesión que lo respalda es el interactivo de **My Signins** de las **09:01:58** desde la misma IP, con el `sessionId` **`a7f3c2e1-58b4-4d0a-9e6f-1c2d3b4a5f60`**: la sesión robada. El método se registró «satisfecho por la reclamación del token», sin que Inés aprobara nada.

## 3. El de asoto

| Hora UTC | Actividad | IP |
| --- | --- | --- |
| 15/01 08:10:59 | User started security info registration | 203.0.113.88 |
| 15/01 08:11:30 | User registered security info | 203.0.113.88 |

Registrado a las **08:11:30** del 15/01 desde **203.0.113.88**, respaldado por el inicio de sesión de My Signins de las 08:10:41 con la sesión robada de Andrea (`e2b7d940…`, nacida en el proxy a las 07:58:14). En común con el de Inés: misma IP de reutilización, mismo nombre de dispositivo («iPhone 14»), mismo agente de usuario y el mismo patrón: robo AiTM, reutilización y registro del método a los pocos minutos. Es el mismo operador con el mismo teléfono.

## 4. El TAP de nvera

`Admin registered security info` a las **16:47:31** del 18/01, con `Method = Temporary Access Pass` y `MethodDetail = Lifetime: 60 minutes; IsUsableOnce: True; StartDateTime: 2027-01-18T16:47:31Z`. Lo registró **`ralcaraz@soportenetlevante.example`**: un usuario cuyo `homeTenantId` es `5b1d7c3e-90a2-4f81-b6d4-3e2c71a9f0d5` (SoporteNet Levante) y que actúa en Citrimed a través de GDAP, desde 192.0.2.200 (oficinas de SoporteNet). No es una cuenta de Citrimed ni un invitado: es un técnico del proveedor con el rol Authentication Administrator. A las 16:52:10 se usa el TAP desde 2001:db8:4a1c:9::7 y a las 16:53:44 se registra el tercer «iPhone 14».

## 5. Tabla de eventos de las cuentas afectadas

| Hora UTC | Cuenta | Actividad | Método/dispositivo | Iniciado por | IP | Autor |
| --- | --- | --- | --- | --- | --- | --- |
| 07/01 09:02:44 | inavarro | User registered security info | iPhone 14 | inavarro@citrimed.example | 203.0.113.88 | Atacante |
| 15/01 08:11:30 | asoto | User registered security info | iPhone 14 | asoto@citrimed.example | 203.0.113.88 | Atacante |
| 18/01 16:47:31 | nvera | Admin registered security info | Temporary Access Pass | ralcaraz@soportenetlevante.example | 192.0.2.200 | Help desk engañado (atacante) |
| 18/01 16:53:44 | nvera | User registered security info | iPhone 14 | nvera@citrimed.example | 2001:db8:4a1c:9::7 | Atacante |
| 26/01 19:41:02 | inavarro | Admin deleted security info | iPhone 14 | adm-portuno@citrimed.example | 192.0.2.10 | Contención (Faro/Pablo) |
| 26/01 19:41:38 | asoto | Admin deleted security info | iPhone 14 | adm-portuno@citrimed.example | 192.0.2.10 | Contención (Faro/Pablo) |
| 26/01 19:43:09 | nvera | Admin deleted security info | iPhone 14 | adm-portuno@citrimed.example | 192.0.2.10 | Contención (Faro/Pablo) |
| 26/01 21:14:22 | inavarro | User registered security info | SM-A546B | inavarro@citrimed.example | 192.0.2.10 | Recuperación (Inés con Pablo) |

Fíjate en dos detalles. La eliminación del de nvera es de las 19:43, dos minutos después de las otras dos; si consultaste la auditoría antes de esa hora no aparece. Y el registro de Inés de las 21:14 desde la sede es la recuperación: vuelve a dar de alta su Samsung con Pablo delante.

## 6. ¿Otros usuarios con métodos registrados desde IP del atacante?

**No.** 0 eventos de registro de métodos de otras cuentas proceden de IP del atacante. Los otros 58 registros del periodo (hasta las 19:42 del 26/01) son de 57 personas, todos desde la sede (192.0.2.10), redes móviles españolas (AS64497) o, en el caso del TAP de diciembre para una alta nueva, desde SoporteNet con su ticket. Ninguno usa «iPhone 14» ni coincide con un inicio de sesión desde 203.0.113.88, 198.51.100.44 o AS64510.

Con estos datos, 64 eventos de registro y eliminación entre el 1 de diciembre y las 19:42 del 26 de enero: 58 legítimos y 6 de la tabla del libro (cuatro del atacante y dos de la contención).

## 7. Directiva propuesta

Una directiva de acceso condicional sobre la **acción de usuario «Registrar información de seguridad»** (`urn:user:registersecurityinfo`), para todos los usuarios, que exija estar en la ubicación de la sede **o** usar un dispositivo conforme (y, para los TAP, exigir además intensidad de autenticación resistente al phishing para quien los emite). El registro de las 09:02:44 se hizo desde un alojamiento en Alemania sin dispositivo: habría fallado. Es la directiva CA07 que se creó en la contención (paso 11), ampliada también a `urn:user:registerdevice` para el registro de dispositivos.

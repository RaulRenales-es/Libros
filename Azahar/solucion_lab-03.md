# Solución del laboratorio 3: montar el laboratorio y cargar los primeros registros

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1 a 3. Herramientas, clúster y carga

No hay una única respuesta: anota en el cuaderno la versión de PowerShell (`$PSVersionTable`), de los módulos (`Get-Module -ListAvailable Microsoft.Graph*, ExchangeOnlineManagement, Microsoft-Extractor-Suite`), de `jq --version` y de la CLI de Azure. En el clúster gratuito, crea la base de datos `Azahar`, ejecuta las dos órdenes `.create` del fichero `.kql` y carga el JSON con el *mapping* `GraphSignIn`. Comprueba la carga:

```
SigninLogs | count          // 500
SigninLogs | summarize min(TimeGenerated), max(TimeGenerated)
```

El primer registro es de las 06:06:39 y el último de las 21:33:34 del 6 de enero (UTC).

## 4. Por usuario y por IP

```
SigninLogs | summarize n=count() by UserPrincipalName | top 5 by n
SigninLogs | summarize n=count(), usuarios=dcount(UserPrincipalName) by IPAddress | top 5 by n
```

Los usuarios con más inicios de sesión en la muestra tienen entre 4 y 5: es un día normal, sin nadie que destaque.

| IP | Inicios de sesión | Qué es |
| --- | --- | --- |
| `192.0.2.10` | 404 | IP de salida de la sede (ubicación con nombre «Sede Molina de Segura», AS64496) |
| `192.0.2.27` | 5 | conexión doméstica de un empleado |
| `192.0.2.42` | 5 | conexión doméstica de un empleado |
| `192.0.2.133` | 4 | conexión doméstica de un empleado |
| `192.0.2.147` | 3 | conexión doméstica de un empleado |

La IP `192.0.2.10` concentra 404 de los 500 registros (81 %): es la salida a Internet de la sede de Molina de Segura. En `networkLocationDetails` aparece como red con nombre. El resto son domicilios (teletrabajo) y redes móviles.

## 5. Fallidos con jq

```
jq '[.[] | select(.status.errorCode != 0) | {u: .userPrincipalName, e: .status.errorCode, r: .status.failureReason}]' L03_EV01_muestra_signins.json
jq '[.[] | select(.status.errorCode != 0)] | length' L03_EV01_muestra_signins.json
```

Hay **18 inicios de sesión fallidos**:

| Código | Significado | Registros |
| --- | --- | --- |
| 50126 | Error validating credentials due to invalid username or password. | 18 |

Son contraseñas mal escritas al desbloquear el portátil o al abrir Teams en el móvil, desde la sede, domicilios y redes móviles españolas. En 17 de los 18 casos, la misma persona inicia sesión correctamente poco después (en los portátiles, a los 14 segundos); los demás son empleados de almacén que no vuelven a intentarlo ese día. Nada sospechoso.

## 6. Comparación con tu tenant de pruebas

Respuesta orientativa. En la exportación de `Get-MgAuditLogSignIn` (v1.0) aparecen campos que este volcado anonimizado no tiene o tiene vacíos, como `appliedEventListeners`, `servicePrincipalId` relleno, `mfaDetail` (en algunas versiones), `location.geoCoordinates` con coordenadas, `riskEventTypes` (además de `riskEventTypes_v2`) y, en beta, `authenticationAppDeviceDetails`, `sessionLifetimePolicies` o `managedIdentityType`. Al revés, el volcado incluye `autonomousSystemNumber` y `uniqueTokenIdentifier`, que en v1.0 solo aparecen en algunas versiones de la API o en los registros de la cuenta de almacenamiento. La lección: los nombres y la presencia de campos cambian entre la API v1.0, la beta, Log Analytics y la cuenta de almacenamiento. Por eso el manifiesto anota siempre la herramienta y la orden.

## 7. Cuaderno

Cada acción en tu tenant de pruebas, con hora UTC: creación del usuario ficticio, inicio de sesión, exportación, configuración de diagnóstico. Es la misma disciplina que Clara aplica a `faro.ir` en el caso.

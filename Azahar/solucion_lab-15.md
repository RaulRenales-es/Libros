# Solución del laboratorio 15: qué leyó el atacante

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Atacante frente a legítimo

5.724 registros `MailItemsAccessed`. Criterio: **`AppAccessContext.AADSessionId` en la lista de sesiones del atacante o `ClientAppId` = PDF Sync Assistant** (3b8f6d1e-5a0c-4e27-9c71-8d2f4a6b9e03). Así salen 4.844 registros del atacante y 880 legítimos.

```kql
let S = externaldata(s:string, cuenta:string, origen:string) [h@"...L15_sesiones_atacante.txt"] with (format="tsv", ignoreFirstRecord=true) | where s !startswith "#";
UALn() | where Operation == "MailItemsAccessed"
| extend atk = AADSessionId in ((S | project s)) or ClientAppId == "3b8f6d1e-5a0c-4e27-9c71-8d2f4a6b9e03"
| summarize count() by atk, tostring(AuditData.MailboxOwnerUPN), ClientInfoString
```

Comprobación cruzada: ninguno de los legítimos sale de una IP del atacante y ninguno de los del atacante, de la sede, de casa de Inés o de los dispositivos `CIT-`.

## 2. Sync y limitados

- Del atacante: **0 Sync y 0 limitados**. Todos son *Bind* de un mensaje (OWA) o de uno o dos (aplicación): la lista es exacta.
- Legítimos: 67 *Sync* (Outlook de escritorio sincronizando carpetas al arrancar, `Client=MSExchangeRPC`) y **1 limitado**: 19/01 07:18:06, mrobles, `IsThrottled` = True. Al superar los 1.000 registros en 24 horas, Exchange deja de registrar `MailItemsAccessed` de ese buzón durante 24 horas. Ese día, en el buzón de Marta, no se puede afirmar qué se leyó; pero el acceso delegado del atacante fue el 11/01 y no el 19, así que no afecta.

## 3 y 4. Mensajes distintos por buzón y vía

Para `MailItemsAccessed`, expande `Folders[].FolderItems[].InternetMessageId`. Para Graph, extrae el identificador de `RequestUri` (`/me/messages/{id}`, con o sin `/attachments`) y tradúcelo con la columna `GraphId` del índice.

| Buzón | Vía | Mensajes distintos |
| --- | --- | --- |
| inavarro | OWA (sesión robada y dispositivo registrado) | 1.906 |
| inavarro | PDF Sync Assistant (Graph) | 2.311 |
| mrobles | OWA, delegado, desde la cuenta de inavarro | 167 |
| asoto | OWA | 211 |
| asoto | PDF Sync Assistant (Graph) | 471 |
| nvera | PDF Sync Assistant (Graph) | 388 |

En el UAL, los Bind de la aplicación también están (con `ClientAppId`), y dan los mismos mensajes que Graph: 2.311 en inavarro, 471 en asoto y 388 en nvera. Dos fuentes independientes, el mismo resultado.

## 5. Total y datos personales

Eliminadas las coincidencias (483 mensajes de Inés y 78 de Andrea leídos por las dos vías): **4.893 mensajes distintos** (inavarro 3.734, mrobles 167, asoto 604, nvera 388).

De ellos, **612 llevan etiqueta de datos personales**, con **212 empleados** afectados. Por categoría: identificativos 612, bancarios 319, salud 1. El de salud es «Justificante médico (confidencial)».

## 6. El buzón de mrobles

- **Quién**: la cuenta de inavarro (`UserId` inavarro, `MailboxOwnerUPN` mrobles, `LogonType` = 2, delegado).
- **Cuándo**: 11/01 de 10:14:08 a 10:51:12, 167 registros, 167 mensajes. Marta estaba en Rotterdam.
- **Desde dónde**: 2001:db8:4a1c:7::51, proxy residencial (AS64510).
- **Dispositivo**: `DESKTOP-K7Q2MV9`, sesión `3561542f-3ad0-c6e3-61f7-58de1fe9f979` del dispositivo registrado ese día.
- **Permiso**: `FullAccess` de inavarro sobre mrobles en `L15_EV06_mailbox_permissions.json` (Inés lleva el día a día de la directora financiera). También tiene `SendOnBehalf`, pero no hay ningún `Send`, `SendAs` ni `SendOnBehalf` en el buzón de Marta: leyó, no escribió.
- **Qué**: la carpeta Van Dijk entera (el hilo de facturas desde diciembre, el contrato de 2025) y mensajes de su bandeja.

## 7. Buzones al alcance de cada cuenta

| Cuenta | Buzones con permiso delegado | ¿Los abrió el atacante? |
| --- | --- | --- |
| inavarro | mrobles (FullAccess, SendOnBehalf), facturas (FullAccess), cobros (FullAccess) | Solo mrobles |
| asoto | exportacion (FullAccess, SendAs), pedidos (FullAccess) | No |
| nvera | rrhh (FullAccess) | No hay `MailItemsAccessed` sobre rrhh. La aplicación usa `/me/` y no llega a buzones delegados |

Merece la pena decirlo en el informe: el buzón de RR. HH. estaba a un clic y no hay registros de acceso. Es una afirmación sólida porque ninguna sesión del atacante tiene registros limitados.

## 8. Párrafo para el informe

> Entre el 7 y el 26 de enero de 2027, el atacante accedió a **4.893 mensajes distintos** de cuatro buzones: 3.734 de Inés Navarro (por Outlook en la web y mediante la aplicación PDF Sync Assistant), 167 de Marta Robles (mediante el permiso delegado de la cuenta de Inés, el 11 de enero), 604 de Andrea Soto y 388 de Nicolás Vera. La lista procede de los registros `MailItemsAccessed` del registro unificado de auditoría y de los registros de actividad de Microsoft Graph, que coinciden; ninguno de los registros del atacante es de tipo *Sync* ni está limitado, por lo que la lista es completa para esos buzones y ese periodo. 612 de esos mensajes contienen datos personales de 212 empleados (identificativos y, en parte, bancarios; uno, de salud). No hay indicios de acceso a otros buzones delegados ni de envíos en nombre de Marta Robles.

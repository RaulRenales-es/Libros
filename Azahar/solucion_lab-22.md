# Solución del laboratorio 22: el plan de contención

*Forense Microsoft 365 y Entra ID a fondo* · Caso Azahar · Material del docente y del lector que ya ha hecho el laboratorio.
Todas las horas en UTC salvo que se indique otra cosa. Todos los datos son ficticios.


## 1. Vías de acceso del atacante

| Cuenta | Vías abiertas el 26/01 a las 18:40 |
| --- | --- |
| inavarro | Contraseña conocida · Authenticator «iPhone 14» (07/01 09:02) · PRT de `DESKTOP-K7Q2MV9` · token de actualización de PDF Sync · reglas `..` y `...` · FullAccess sobre mrobles, facturas y cobros |
| asoto | Contraseña conocida · Authenticator «iPhone 14» (15/01) · token de PDF Sync · sesión de navegador · reenvío a freemail y regla `.` · FullAccess/SendAs sobre exportacion y pedidos |
| nvera | Sin contraseña nueva (entró con TAP) · Authenticator «iPhone 14» (18/01) · token de PDF Sync · FullAccess sobre rrhh |
| portuno, lgarcia | Solo la contraseña (sin métodos ni sesiones del atacante) |

Además, de tenant: la aplicación PDF Sync Assistant habilitada, la configuración de consentimiento abierta, CA05 en solo informe y el dominio parecido sin bloquear.

## 2. Un plan razonable

1. **Preservar** lo que se va a tocar (ya hecho a las 18:15–18:50).
2. **Bloquear el inicio de sesión** de las tres cuentas: corta tokens nuevos por cualquier vía.
3. **Revocar sesiones**: invalida tokens de actualización y el PRT (para Entra ID).
4. **Cerrar las vías persistentes que no dependen de la contraseña**: concesiones y app (deshabilitar), dispositivo (deshabilitar), métodos del atacante.
5. **Restablecer contraseñas** de las cinco cuentas cuya contraseña conoce.
6. **Buzón**: reglas, reenvío, revisar permisos delegados.
7. **Tenant**: bloquear dominio y destinatario, CA de bloqueo de IP, CA05 activada, consentimiento restringido, restricción de registro de métodos y dispositivos.
8. **Recuperar** las cuentas con la persona delante y nuevo registro de métodos.
9. **Vigilar** 30 días.

El orden importa en un punto: mientras haya una vía abierta (la app o el PRT), el atacante puede ver que le están echando y reaccionar. Por eso se bloquea primero y se cierra todo en una ventana corta.

## 3. Frente al ejecutado

El plan ejecutado es casi el mismo. Lo que haría distinto:

- **Aplicación antes que contraseñas**: deshabilitar PDF Sync Assistant (19:45) **antes** de restablecer contraseñas (19:08). La revocación de las 19:05 ya invalidaba sus tokens, pero la entidad de servicio seguía habilitada 40 minutos; si el atacante tenía otra concesión que no conociéramos, podía usarla.
- **Métodos antes del desbloqueo, pero también antes de las contraseñas**: un atacante con su Authenticator y la contraseña nueva por teléfono (ingeniería social al help desk) habría podido volver.
- **nvera**: Nicolás seguía de permiso. Mejor dejar su cuenta **bloqueada** hasta su vuelta en vez de desbloquearla a las 21:26.
- Revisar los **permisos delegados** (FullAccess de inavarro sobre mrobles): no son del atacante, pero amplían el alcance de cualquier compromiso futuro.

## 4. Verificación en la auditoría

| Paso del cuaderno | Evento | Hora real (UTC) | Ejecuta | Objetivo |
| --- | --- | --- | --- | --- |
| 1. Bloquear inicio de sesión (19:02) | `Disable account` | 19:02:05–19:02:39 | adm-portuno@citrimed.example | inavarro, asoto, nvera |
| 2. Revocar sesiones (19:05) | `Update StsRefreshTokenValidFrom Timestamp` | 19:05:11–19:05:39 | adm-portuno@citrimed.example | inavarro, asoto, nvera |
| 3. Restablecer contraseñas (19:08–19:20) | `Reset user password` | 19:08:40–19:26:14 | adm-portuno@citrimed.example | inavarro, asoto, nvera, portuno, lgarcia |
| 4. Eliminar reglas (19:39) | `Remove-InboxRule` (UAL) | 19:39:04–19:39:42 | adm-portuno | inavarro ×2, asoto |
| 5. Quitar reenvío (19:40) | `Set-Mailbox` (UAL) | 19:40:21 | adm-portuno | asoto |
| 6. Eliminar Authenticator (19:41–19:43) | `Admin deleted security info` | 19:41:02–19:43:09 | adm-portuno@citrimed.example | inavarro, asoto, nvera |
| 7. Concesiones y app (19:44–19:45) | `Remove delegated permission grant / Update service principal` | 19:44:12–19:45:20 | adm-portuno@citrimed.example | Microsoft Graph, PDF Sync Assistant |
| 8. Deshabilitar dispositivo (19:46) | `Update device` | 19:46:31 | adm-portuno@citrimed.example | DESKTOP-K7Q2MV9 |
| 9. Lista de bloqueados (19:52) | `New-TenantAllowBlockListItems` (UAL) | 19:52:08–19:52:39 | adm-portuno | vandijk-koelvervoer.example, andrea.soto.export@freemail.example |
| 10. Ubicación y CA06 (20:05) | `Add named location / Add conditional access policy` | 20:05:11–20:05:48 | adm-portuno@citrimed.example | IP atacante Azahar, CA06 - Bloquear IP atacante Azahar |
| 11. CA05 y CA07 (20:20) | `Update / Add conditional access policy` | 20:20:14–20:22:37 | adm-portuno@citrimed.example | CA05 - Finanzas - dispositivo conforme (solo informe), CA07 - Registro de seguridad y dispositivos solo desde sede o conforme |
| 12. Consentimiento (20:40) | `Update authorization policy` | 20:40:09 | adm-portuno@citrimed.example | Authorization Policy |
| 13. Desbloquear (21:10–21:30) | `Enable account` | 21:12:01–21:26:10 | adm-portuno@citrimed.example | inavarro, asoto, nvera |

**Discrepancia**: el cuaderno dice que el paso 3 se hizo entre las 19:08 y las 19:20. La auditoría muestra el restablecimiento de **lgarcia a las 19:26:14**, seis minutos después. Probablemente se anotó la franja prevista y no la real, o Lorena no contestó al teléfono a la primera. No cambia nada técnico, pero el cuaderno debe corregirse con una entrada nueva (sin tachar la anterior) y el informe debe usar la hora de la auditoría. El resto coincide al minuto.

## 5. Intentos posteriores

37 intentos entre el 26/01 21:58:31 y el 29/01 08:05:49:

| Vía | Intentos | Primero | Último | Resultado | Qué la cerró |
| --- | --- | --- | --- | --- | --- |
| PDF Sync Assistant | 19 | 26/01 22:12:06 | 27/01 12:17:57 | 50173 | Revocación de sesiones (19:05) y eliminación de las concesiones; después, la app deshabilitada |
| Contraseña antigua de inavarro, asoto y nvera | 14 | 26/01 21:58:31 | 29/01 08:05:49 | 50126 | Restablecimiento de contraseña (19:08–19:13) |
| DESKTOP-K7Q2MV9 | 3 | 26/01 22:15:08 | 26/01 22:44:20 | 135011 | Dispositivo deshabilitado (19:46) |
| Contraseña antigua de lgarcia | 1 | 27/01 10:26:33 | 27/01 10:26:33 | 50126 | Restablecimiento de contraseña (19:26) |

Todos desde las IP conocidas del atacante. Después del 29/01, nada.

## 6. ¿Algún resultado 0?

**Ninguno.** Un 0 después de la contención significaría una vía que no conocíamos y que seguía abierta (otra aplicación, otro método, otro dispositivo, un token no revocado) o una cuenta comprometida de nuevo. Habría que tratarlo como un incidente nuevo: bloquear de inmediato y volver a la fase de alcance.

## 7. Cambios de la investigación y su reversión

| Cambio | Cuándo | ¿Revertido? | Evidencia |
| --- | --- | --- | --- |
| Cuenta `faro.ir` creada | 26/01 15:11:42 | Deshabilitada el 05/02 10:16:05 | `Disable account` (reversión) |
| Roles Global Reader y Security Reader a faro.ir | 26/01 15:12:58 y 15:13:07 | **No** | No hay `Remove member from role` en la auditoría del 05/02 |
| Exclusión de faro.ir en CA03 | 26/01 16:12:40 | Sí, 05/02 10:14:22 | `Update conditional access policy` con los valores invertidos |
| faro.ir en eDiscovery Manager | 27/01 08:52:14 | Sí, 05/02 10:15:31 | `Remove-RoleGroupMember` (UAL) |

El libro dice que Pablo «revirtió la exclusión, retiró el rol eDiscovery Manager y deshabilitó la cuenta». Los dos roles de directorio **siguen asignados** a una cuenta deshabilitada. No es un riesgo inmediato, pero si alguien la habilita por error tendrá lectura global. Recomendación: quitar los roles y eliminar la cuenta cuando termine el plazo de conservación del caso.

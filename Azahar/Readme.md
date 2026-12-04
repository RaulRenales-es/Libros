# 🔎 FORENSE MICROSOFT 365 Y ENTRA ID A FONDO

### De cero a analista DFIR en la nube con 25 laboratorios prácticos: resolviendo el caso Azahar

**Autor: Raúl Renales Agüero**  
**Serie DFIR · Volumen 2**

![DFIR](https://img.shields.io/badge/Disciplina-DFIR-blue)
![Microsoft 365](https://img.shields.io/badge/Plataforma-Microsoft%20365-0078D6)
![Entra ID](https://img.shields.io/badge/Identidad-Entra%20ID-0078D4)
![Laboratorios](https://img.shields.io/badge/Laboratorios-25-green)
![Nivel](https://img.shields.io/badge/Nivel-Iniciación%20a%20Avanzado-orange)
![Idioma](https://img.shields.io/badge/Idioma-Español-red)

---

## 📖 Acerca del libro

Bienvenido al repositorio oficial de laboratorios prácticos del libro **FORENSE MICROSOFT 365 Y ENTRA ID A FONDO**.

Este espacio reúne los recursos de los 25 laboratorios que acompañan al segundo volumen de la serie DFIR, dedicado a la investigación forense y la respuesta a incidentes en la nube de Microsoft.

A través del **caso Azahar**, te incorporarás al equipo de Faro DFIR para investigar un fraude de pago de tipo Business Email Compromise (BEC) sufrido por Citrícola del Mediterráneo (Citrimed). Tendrás que interpretar registros de identidad, correo y colaboración, reconstruir la actividad del atacante, contrastar hipótesis y documentar tus conclusiones.

No hay discos que clonar: las evidencias son registros, configuraciones y contenidos que pueden caducar. No se trata únicamente de aprender a utilizar herramientas, sino de aprender a pensar como un investigador.

No es necesario haber leído el primer volumen, *Forense Windows a fondo*.

🌐 Web del libro: [raulrenales.es/azahar](https://raulrenales.es/azahar)

---

## 🎯 Objetivos de aprendizaje

- Identificar, adquirir y preservar evidencias de Microsoft 365 antes de que caduquen.
- Comprender la influencia de las licencias y las políticas de retención.
- Interpretar los inicios de sesión interactivos y no interactivos de Entra ID.
- Investigar el robo y la reutilización de sesiones y tokens.
- Analizar métodos de autenticación, acceso condicional, dispositivos y aplicaciones OAuth.
- Correlacionar la auditoría de Entra ID, Microsoft Graph y el registro unificado de auditoría.
- Investigar reglas de buzón, accesos a mensajes, permisos y fraudes de correo.
- Analizar cabeceras, seguimiento de mensajes, eDiscovery y elementos recuperables.
- Investigar actividad en SharePoint, OneDrive y Teams.
- Aplicar KQL a la búsqueda de amenazas y correlación de registros.
- Planificar la contención sin destruir evidencias relevantes.
- Construir líneas temporales unificadas y elaborar informes técnicos, ejecutivos y periciales.

---

## 📂 Acceso a los laboratorios

Cada laboratorio dispone de un paquete de recursos y una solución comentada. Los títulos corresponden a los ejercicios del libro.

| Laboratorio | Actividad | Acceso a los recursos | Solución |
| :---: | :--- | :--- | :--- |
| 01 | El plan de preservación | [📁 Laboratorio 01](./lab-01.zip) | [📄 Solución 01](./solucionario_lab-01.md) |
| 02 | El inventario del tenant | [📁 Laboratorio 02](./lab-02.zip) | [📄 Solución 02](./solucionario_lab-02.md) |
| 03 | Montar el laboratorio y cargar los primeros registros | [📁 Laboratorio 03](./lab-03.zip) | [📄 Solución 03](./solucionario_lab-03.md) |
| 04 | Adquirir y comprobar la completitud | [📁 Laboratorio 04](./lab-04.zip) | [📄 Solución 04](./solucionario_lab-04.md) |
| 05 | La vida normal de Inés y la línea que no encaja | [📁 Laboratorio 05](./lab-05.zip) | [📄 Solución 05](./solucionario_lab-05.md) |
| 06 | Seguir la sesión robada | [📁 Laboratorio 06](./lab-06.zip) | [📄 Solución 06](./solucionario_lab-06.md) |
| 07 | Los métodos de autenticación | [📁 Laboratorio 07](./lab-07.zip) | [📄 Solución 07](./solucionario_lab-07.md) |
| 08 | Leer el acceso condicional | [📁 Laboratorio 08](./lab-08.zip) | [📄 Solución 08](./solucionario_lab-08.md) |
| 09 | La auditoría de Entra ID y el help desk | [📁 Laboratorio 09](./lab-09.zip) | [📄 Solución 09](./solucionario_lab-09.md) |
| 10 | El dispositivo fantasma | [📁 Laboratorio 10](./lab-10.zip) | [📄 Solución 10](./solucionario_lab-10.md) |
| 11 | La aplicación del atacante | [📁 Laboratorio 11](./lab-11.zip) | [📄 Solución 11](./solucionario_lab-11.md) |
| 12 | Lo que hizo la aplicación | [📁 Laboratorio 12](./lab-12.zip) | [📄 Solución 12](./solucionario_lab-12.md) |
| 13 | Desmontar AuditData | [📁 Laboratorio 13](./lab-13.zip) | [📄 Solución 13](./solucionario_lab-13.md) |
| 14 | Las reglas del atacante | [📁 Laboratorio 14](./lab-14.zip) | [📄 Solución 14](./solucionario_lab-14.md) |
| 15 | Qué leyó el atacante | [📁 Laboratorio 15](./lab-15.zip) | [📄 Solución 15](./solucionario_lab-15.md) |
| 16 | El dominio parecido | [📁 Laboratorio 16](./lab-16.zip) | [📄 Solución 16](./solucionario_lab-16.md) |
| 17 | Recuperar lo borrado | [📁 Laboratorio 17](./lab-17.zip) | [📄 Solución 17](./solucionario_lab-17.md) |
| 18 | La exfiltración de SharePoint | [📁 Laboratorio 18](./lab-18.zip) | [📄 Solución 18](./solucionario_lab-18.md) |
| 19 | Los mensajes del atacante en Teams | [📁 Laboratorio 19](./lab-19.zip) | [📄 Solución 19](./solucionario_lab-19.md) |
| 20 | Lo que Microsoft sabía | [📁 Laboratorio 20](./lab-20.zip) | [📄 Solución 20](./solucionario_lab-20.md) |
| 21 | El barrido | [📁 Laboratorio 21](./lab-21.zip) | [📄 Solución 21](./solucionario_lab-21.md) |
| 22 | El plan de contención | [📁 Laboratorio 22](./lab-22.zip) | [📄 Solución 22](./solucionario_lab-22.md) |
| 23 | La pared | [📁 Laboratorio 23](./lab-23.zip) | [📄 Solución 23](./solucionario_lab-23.md) |
| 24 | El informe | [📁 Laboratorio 24](./lab-24.zip) | [📄 Solución 24](./solucionario_lab-24.md) |
| 25 | Vega Baja | [📁 Laboratorio 25](./lab-25.zip) | [📄 Solución 25](./solucionario_lab-25.md) |

Los laboratorios 1 a 24 siguen el caso Azahar. El laboratorio 25, **Vega Baja**, es un caso independiente que deberás resolver aplicando lo aprendido.

---

## 📦 Contenido de los laboratorios

| Recurso | Descripción |
| --- | --- |
| Volcados forenses | Registros y exportaciones del tenant de laboratorio. |
| MANIFIESTO.txt | Origen, herramienta, versión, consulta u orden, filtro e integridad de cada volcado. |
| Hashes SHA-256 | Valores de referencia para verificar la integridad. |
| Scripts de apoyo | Utilidades complementarias de adquisición, procesamiento y análisis, según corresponda. |
| Solución comentada | Resolución razonada de las cuestiones planteadas en el libro. |

---

## 🔬 Volcados de un tenant de laboratorio

Ningún volcado procede de un tenant de producción. El caso se reprodujo en tenants de laboratorio propios del autor, con usuarios ficticios y correo sintético. Los registros exportados se transformaron para ajustar dominios, identificadores, direcciones IP y fechas al escenario narrativo. El anexo A explica su construcción y limitaciones.

### Evidencias del caso Azahar

| ID | Contenido | Formato |
| --- | --- | --- |
| EV-01 | Inicios de sesión interactivos de Entra ID | JSON |
| EV-02 | Inicios de sesión no interactivos de Entra ID | JSON |
| EV-03 | Registros de auditoría de Entra ID | JSON |
| EV-04 | Registros de actividad de Microsoft Graph | JSON |
| EV-05 | Registro unificado de auditoría de Microsoft 365 | CSV |
| EV-06 | Configuración del tenant: reglas, permisos, aplicaciones, métodos, dispositivos y directivas | JSON |
| EV-07 | Seguimiento de mensajes y cabeceras de los mensajes clave | CSV y EML |
| EV-08 | Exportación de eDiscovery de cuatro buzones y de los chats de Teams | PST y JSON |
| EV-09 | Usuarios y detecciones de riesgo de Identity Protection | JSON |
| EV-10 | Documentación de la empresa, el banco y el proveedor de servicios | PDF y TXT |

La distribución de cada evidencia entre los laboratorios depende de los objetivos del ejercicio.

> [!IMPORTANT]
> Los materiales son didácticos y no contienen datos personales reales. Su análisis está condicionado por los filtros, la retención, las licencias y las limitaciones de las fuentes y herramientas. La ausencia de un evento no demuestra por sí sola que una actividad no haya ocurrido.

---

## 🛡️ Integridad y trazabilidad

Cada laboratorio incluye un fichero `MANIFIESTO.txt` que documenta,
para cada volcado:

- Identificador de la evidencia de origen.
- Registro o artefacto exportado.
- Herramienta utilizada.
- Versión de la herramienta.
- Orden o consulta exacta empleada y filtro aplicado.
- Hash SHA-256 del fichero resultante.

La comprobación de integridad debe ser el primer paso de cualquier
laboratorio.

### Verificación desde Windows con PowerShell

```powershell
Get-FileHash -Path ".\L05_EV01_SignIns_inavarro.json" -Algorithm SHA256
```

### Verificación desde Windows con CertUtil

```cmd
certutil -hashfile L05_EV01_SignIns_inavarro.json SHA256
```

### Verificación desde Linux

```bash
sha256sum L05_EV01_SignIns_inavarro.json
```

El resultado obtenido debe compararse con el valor SHA-256 registrado
en el manifiesto correspondiente.

> [!WARNING]
> Si los valores no coinciden, no continúes con el análisis hasta
> determinar el motivo de la discrepancia. Descarga nuevamente el
> fichero y repite la verificación.

La coincidencia del hash permite comprobar la integridad del fichero
respecto al valor de referencia, pero no demuestra por sí sola la
autenticidad de la evidencia original ni garantiza la corrección
del procesamiento realizado.

---

## 🏷️ Nomenclatura de los ficheros

Los volcados utilizan una nomenclatura común que facilita su
identificación y trazabilidad:

```text
LXX_EVXX_ARTEFACTO.ext
```

Ejemplo:

```text
L05_EV01_SignIns_inavarro.json
```

| Elemento | Significado |
| --- | --- |
| L05 | Laboratorio número 5. |
| EV01 | Evidencia identificada como EV-01. |
| MFT | Registro o artefacto exportado. |
| .json | Formato del fichero resultante. |

Esta estructura permite relacionar cada fichero con el laboratorio,
la evidencia de origen y el artefacto objeto de análisis.

---

## 🧰 Entorno de trabajo recomendado

- Estación de análisis Windows o Linux.
- PowerShell 7 y módulos de Microsoft Graph y Exchange Online.
- Microsoft-Extractor-Suite.
- Python 3 con pandas y jq.
- Editor de texto capaz de gestionar ficheros grandes.
- Timeline Explorer o una hoja de cálculo.
- Motor de consultas KQL, como Azure Data Explorer.
- Tenant de Microsoft 365 de pruebas para reproducir artefactos, si se dispone de él.

| Herramienta | Aplicación |
| --- | --- |
| [Microsoft Graph PowerShell](https://learn.microsoft.com/powershell/microsoftgraph/) | Adquisición y consulta de datos de identidad. |
| [Exchange Online PowerShell](https://learn.microsoft.com/powershell/exchange/exchange-online-powershell) | Consulta de buzones, reglas y configuración. |
| [Microsoft-Extractor-Suite](https://github.com/invictus-ir/Microsoft-Extractor-Suite) | Adquisición de registros y configuración de Microsoft 365. |
| [Microsoft Purview](https://purview.microsoft.com/) | Auditoría y eDiscovery. |
| [Azure Data Explorer](https://dataexplorer.azure.com/) | Análisis de registros mediante KQL. |
| [jq](https://jqlang.org/) | Filtrado y transformación de JSON. |
| [pandas](https://pandas.pydata.org/) | Procesamiento y correlación de datos. |
| [Timeline Explorer](https://ericzimmerman.github.io/) | Visualización y filtrado de resultados tabulares. |

Los ejercicios parten de volcados disponibles para su análisis local. Para reproducir la adquisición y determinados artefactos consulta el capítulo 3: la disponibilidad de tenants de prueba, registros y funcionalidades depende de las licencias y condiciones de Microsoft.

---

## 🧭 Metodología de resolución

Se recomienda seguir el siguiente procedimiento en cada laboratorio:

1. Leer el capítulo correspondiente del libro.
2. Comprender el contexto de la investigación.
3. Descargar los recursos del laboratorio.
4. Revisar el fichero MANIFIESTO.txt.
5. Verificar los hashes SHA-256.
6. Identificar los artefactos disponibles.
7. Analizar los resultados y localizar los hallazgos relevantes.
8. Correlacionar la información con otros artefactos.
9. Formular y contrastar hipótesis.
10. Documentar las respuestas y conclusiones.
11. Consultar la solución comentada.
12. Completar las actividades del apartado *Para profundizar*.

### Documentación de hallazgos

Puedes utilizar la siguiente estructura para registrar los resultados
de tu investigación:

| Fecha | Hora (UTC) | Descripción del hallazgo | Tipo de evidencia | Cuenta / servicio / recurso | Comentarios |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

Trabaja en **UTC**, salvo indicación expresa. En el caso Azahar, Murcia utiliza UTC+1 en enero. Los portales pueden mostrar la zona horaria del navegador; conserva las marcas temporales originales y documenta cualquier conversión.

Diferencia siempre entre los hechos observados, las inferencias
realizadas y las hipótesis pendientes de confirmar.

---

## 🧪 Para profundizar

Reproduce los artefactos en un tenant de pruebas propio, utilizando cuentas y contenidos sintéticos. Practica la exportación de registros, la interpretación de campos, las consultas KQL y la validación de hallazgos sin utilizar datos de terceros.

Los anexos del libro ofrecen material de referencia: operaciones y códigos, biblioteca KQL, script de adquisición en PowerShell, glosario, retención y licencias, guía de las primeras 24 horas de un BEC, plantillas y autoevaluación.

---

## 📥 Descarga de los recursos

Puedes descargar individualmente los ficheros de cada laboratorio
desde los enlaces de la tabla de laboratorios.

También puedes clonar el repositorio completo mediante Git:

```bash
git clone https://github.com/RaulRenales-es/Libros.git
cd Libros/Azahar
```

Si ya tienes una copia local del repositorio, puedes actualizarla
mediante:

```bash
git pull
```

Repositorio oficial:

https://github.com/RaulRenales-es/Libros/tree/main/Azahar

---

## ⚠️ Aviso sobre las soluciones

Cada laboratorio dispone de una solución comentada que permite
contrastar los resultados obtenidos durante el análisis.

Sin embargo, te recomiendo seguir una regla sencilla:

> **No consultes la solución hasta haber escrito tus propias respuestas.**

En este oficio, el valor no está únicamente en llegar a la respuesta
correcta, sino en ser capaz de justificar con evidencias por qué
esa respuesta es correcta.

Una conclusión sin respaldo técnico no constituye un hallazgo
forense suficientemente fundamentado.

---

## 📊 Seguimiento del aprendizaje

Utiliza esta lista como referencia para registrar tu progreso
en una copia local del documento.

- [ ] Laboratorio 01
- [ ] Laboratorio 02
- [ ] Laboratorio 03
- [ ] Laboratorio 04
- [ ] Laboratorio 05
- [ ] Laboratorio 06
- [ ] Laboratorio 07
- [ ] Laboratorio 08
- [ ] Laboratorio 09
- [ ] Laboratorio 10
- [ ] Laboratorio 11
- [ ] Laboratorio 12
- [ ] Laboratorio 13
- [ ] Laboratorio 14
- [ ] Laboratorio 15
- [ ] Laboratorio 16
- [ ] Laboratorio 17
- [ ] Laboratorio 18
- [ ] Laboratorio 19
- [ ] Laboratorio 20
- [ ] Laboratorio 21
- [ ] Laboratorio 22
- [ ] Laboratorio 23
- [ ] Laboratorio 24
- [ ] Laboratorio 25

---

## 🎓 Finalidad educativa

Los materiales están orientados a la formación en informática forense, respuesta a incidentes y ciberseguridad defensiva en la nube.

El caso Azahar es ficticio. Las compañías, personas, dominios, direcciones IP e indicadores de compromiso son inventados. Las técnicas deben aplicarse únicamente sobre tenants propios o con autorización expresa y por escrito de su titular. Limita la investigación a las cuentas, fechas y datos autorizados y documenta cada búsqueda.

Microsoft, Microsoft 365, Entra y los demás productos de Microsoft son marcas de Microsoft Corporation. Esta obra no está patrocinada, avalada ni revisada por Microsoft.

---

## 🐛 Erratas y sugerencias

Si detectas errores en los materiales, inconsistencias en los
resultados, problemas con los hashes o posibles mejoras, puedes
comunicarlos mediante el apartado de incidencias del repositorio.

[Comunicar una incidencia](https://github.com/RaulRenales-es/Libros/issues)

Para facilitar su resolución, indica el número de laboratorio,
el fichero afectado y una descripción detallada del problema.

---

## 👤 Sobre el autor

**Raúl Renales Agüero**

Profesional de la ciberseguridad, especializado en informática
forense, respuesta a incidentes, operaciones de seguridad y formación.

- GitHub: [RaulRenales-es](https://github.com/RaulRenales-es)
- Autor de FORENSE MICROSOFT 365 Y ENTRA ID A FONDO y FORENSE WINDOWS A FONDO.

---

## © Derechos de autor

© 2027 Raúl Renales Agüero.

Material complementario del libro **FORENSE MICROSOFT 365 Y ENTRA ID A FONDO**.

La disponibilidad pública de estos materiales no implica una cesión
de los derechos de propiedad intelectual. Su utilización estará
sujeta a las condiciones de licencia aplicables.

---

**25 laboratorios. Una investigación guiada. Un caso final.**

**Tu objetivo no es encontrar respuestas, sino demostrar qué ocurrió.**

### 🔎 Bienvenido al caso Azahar.


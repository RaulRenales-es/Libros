# Solucionario · Laboratorio 1 (no incluir en lab-01.zip)

**2. Orden de recogida.**
- **PC-CONTA03:** primero el estado previo y las fotos, después el aislamiento de red sin apagar, la memoria, el triaje y por último la imagen en frío.
  - La memoria va antes porque el implante y su conexión a 198.51.100.23:443 solo existen en RAM.
  - El equipo se aísla en el conmutador, no apagándolo.
- **FS01:** primero el aislamiento de red; después la suspensión de la máquina virtual, que conserva su memoria en el hipervisor, y la exportación de los discos.
- **DC01:** solo triaje en vivo.
- **PC-COMER02:** triaje en vivo.
- **Buzón de lferrer:** exportación con autorización de la DPO.

**3. Imagen o triaje.**
- **Imagen completa:** PC-CONTA03, por ser el paciente cero, y FS01, por ser el servidor cifrado y porque se va a sustituir.
- **Triaje:** DC01, porque es el único controlador de dominio y no se puede apagar; PC-COMER02, porque su papel parece secundario.

**4. Actuaciones que alteraron el estado** (deben constar en el cuaderno y en el informe como limitaciones):
- Los dos reinicios de FS01 (04:32 y 04:51), que perdieron la memoria del servidor.
- El acceso SMB a `\\FS01\Compartido` desde PC-SIST04 a las 05:05, que modificó marcas de acceso y dejó ShellBags en un tercer equipo.
- El inicio de sesión de lferrer a las 07:52, que relanzó la persistencia del implante.
- El análisis antivirus de 09:15 a 09:22, que alteró marcas de acceso y pudo poner ficheros en cuarentena.
- Los comandos del estado previo de las 11:15. Son necesarios, pero alteran el equipo y deben documentarse.
- El inicio de sesión con `adm-cibanez` en PC-COMER02 a las 15:12, que genera eventos 4624 y un perfil nuevo.
- El corte de la copia a las 17:02.

**5. Identificadores.**

| ID | Evidencia |
| --- | --- |
| EV-01 | Disco de PC-CONTA03 |
| EV-02 | Memoria de PC-CONTA03 |
| EV-03 | FS01 |
| EV-04 | DC01 |
| EV-05 | PC-COMER02 |
| EV-06 | PST de lferrer |
| EV-07 | Documentación de adquisición |

**6. Cadena de custodia:** entrega a las 17:30 UTC (18:30 locales), de Tomás Ruiz al custodio del CSIRT. Disco Samsung T7 Shield S6SJNS0X104473P, precinto MRD-CSIRT-0047 intacto.

**7. Verificación de hashes:** solo `PC-COMER02_triaje.vhdx` no coincide.
- Adquisición: `0fdc849d…0c83`. Recepción: `44a85892…d265`.
- La causa probable es la copia interrumpida a las 17:02, pero es una hipótesis.
- **Qué hacer:**
  - No analizarla.
  - Documentar la incidencia.
  - Separar la copia defectuosa.
  - Pedir una nueva copia desde la maestra y verificarla.
- **Desenlace del libro:** nueva copia entregada a las 18:40 con precinto MRD-CSIRT-0048. Su hash coincide con el de adquisición.

**8. Zona horaria:** 17:30 UTC equivalen a las 18:30 en Valencia (CET, UTC+1). Se usa UTC porque los artefactos de Windows guardan casi todo en UTC y porque evita errores al cruzar fuentes.

**9. Preguntas de investigación:**
- ¿Por dónde y cuándo entró el atacante?
- ¿Qué equipos y cuentas están comprometidos?
- ¿Salieron datos? ¿Cuáles y adónde?
- ¿Sigue dentro?
- ¿Qué persistencias hay?
- ¿Se vio afectada la entrega de las papeletas?
- ¿Qué hay que cambiar?

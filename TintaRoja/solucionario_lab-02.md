# Solucionario · Laboratorio 2 (no incluir en lab-02.zip)

**1. Preparación de la estación.** Respuesta abierta. Debe incluir la zona horaria UTC, las máquinas sin red, los discos separados, las instantáneas limpias y la versión y el hash de cada herramienta.

**2. Verificación de los volcados.** Todos coinciden con MANIFIESTO.txt y SHA256SUMS.txt.
- Hay que verificar también los volcados porque son el material sobre el que se basan las conclusiones.
- Un volcado alterado o corrupto invalida el análisis aunque la evidencia original esté intacta. Por eso necesita su propia cadena de integridad.

**3. Datos de ewfinfo de EV-01.**

| Campo | Valor |
| --- | --- |
| Examinador | Clara Ibáñez |
| Herramienta | FTK Imager 4.7.1 (ADI4.7.1.2) |
| Caso | 2026-TINTAROJA |
| Descripción | SSD NVMe de 64 GiB de PC-CONTA03 |

- ewfinfo da como fecha de adquisición las 13:05:13. Es la hora local de la estación de adquisición (UTC+1) y corresponde a las 12:05:13 UTC del registro de actuaciones. Hay que documentar la diferencia.
- ewfverify termina con SUCCESS: el MD5 y el SHA-1 guardados coinciden con los recalculados.
  - MD5: 3b1fb54e1c69784d1075d0279045d0a2
  - SHA-1: a07c42c54da5347bfad32cfb3d83995fd19391fe
- Este hash corresponde a los datos del disco. No es el SHA-256 del fichero contenedor del laboratorio 1, y los dos no se pueden comparar.

**4. Particiones de PC-CONTA03.** Esquema GPT con cuatro particiones:

| Partición | Tamaño | Sistema de ficheros |
| --- | --- | --- |
| EFI | 100 MiB | FAT32 |
| MSR | 16 MiB | Ninguno |
| Windows | 62,87 GiB | NTFS |
| Recuperación | ~1 GiB | NTFS |

El volumen de Windows empieza en el sector 239616, que corresponde al desplazamiento 239616 × 512 = 122.683.392 bytes.

**5. BitLocker.** El volumen no está cifrado: la versión es None, está Fully Decrypted y la firma del sector de arranque es NTFS, no -FVE-FS-.
- Si lo estuviera, habría que conseguir la clave de recuperación de AD o Entra ID para poder montarlo y analizarlo.
- Que un portátil de contabilidad no esté cifrado es una debilidad que debe ir en el informe.

**6. Volúmenes de FS01.** Hay un disco GPT de unos 481 GiB:

| Volumen | Sector de inicio | Tamaño | Contenido |
| --- | --- | --- | --- |
| EFI | | | Arranque |
| MSR | | | Reservado |
| C: | 239616 | 79,9 GiB | Sistema |
| Recuperación | | | Entorno de recuperación |
| D: | 169867264 | 400 GiB | Etiqueta «Compartido»: Ediciones, Planificacion, Administracion y Clientes |

El volumen D: es NTFS con clúster de 4 KiB y número de serie 6A3C1E2F3C1DF4B1.

**7. Datos que pedirías además a quien entrega un volcado:**
- Hash de la copia de trabajo de la que salió.
- Identidad de quien lo generó y de un testigo.
- Configuración y zona horaria de la estación.
- Salida completa de la herramienta, sin editar, incluidos sus errores.
- Filtros aplicados.
- Cadena de custodia del propio volcado.

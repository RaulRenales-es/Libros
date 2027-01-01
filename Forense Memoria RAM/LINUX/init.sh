#!/bin/busybox sh
/bin/busybox --install -s /bin
mount -t proc proc /proc; mount -t sysfs sys /sys; mount -t devtmpfs dev /dev
hostname bn-archivo01
ip link set lo up; ip addr add 198.51.100.23/32 dev lo
for p in agenda plantillas respaldo sombra; do cp /bin/demo /opt/$p; done
/opt/agenda agenda &
/opt/plantillas jit &
/opt/respaldo hueco &
/opt/sombra sombra &
/bin/demo servidor &
cp /bin/demo /tmp/.x; /tmp/.x memoria & sleep 3; rm /tmp/.x
sleep 2; ps; echo LISTO
exec sh

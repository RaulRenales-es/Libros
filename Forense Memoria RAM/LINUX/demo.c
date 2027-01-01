// Programas inofensivos para el laboratorio 17. Harmless programs for lab 17.
// Uso / usage: demo agenda | jit | hueco | sombra | memoria | servidor
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <unistd.h>

static void espera(void) { for (;;) pause(); }

static int conecta(int servidor) {
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(8443)};
    inet_pton(AF_INET, "198.51.100.23", &a.sin_addr);
    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (servidor) { bind(s, (void *)&a, sizeof a); listen(s, 4); return accept(s, 0, 0); }
    while (connect(s, (void *)&a, sizeof a)) sleep(1);
    return s;
}

static void region(const char *texto, int codigo) {
    unsigned char *p = mmap(0, 4096, PROT_READ | PROT_WRITE | PROT_EXEC,
                            MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (codigo)                       // funciones minimas: mov eax, n; ret
        for (int i = 0; i < 64; i++) memcpy(p + i * 16, (char[]){0xb8, i, 0, 0, 0, 0xc3}, 6);
    else { memset(p, 0x90, 32); p[32] = 0xc3; }
    strcpy((char *)p + 2048, texto);
}

int main(int c, char **v) {
    const char *m = c > 1 ? v[1] : "";
    if (!strcmp(m, "servidor")) { conecta(1); espera(); }
    if (!strcmp(m, "jit")) { region("motor de plantillas / template engine", 1); espera(); }
    if (!strcmp(m, "hueco")) { region("DEMO-SALITRE baliza=198.51.100.23:8443", 0); espera(); }
    if (!strcmp(m, "memoria")) {      // se copia a un archivo anonimo y se ejecuta desde el
        char b[65536]; int n, e = open("/proc/self/exe", O_RDONLY), f = memfd_create("", 0);
        while ((n = read(e, b, sizeof b)) > 0) write(f, b, n);
        char *arg[] = {"[kworker/0:3]", 0}, *env[] = {"DEMO=inofensivo", 0};
        fexecve(f, arg, env);
    }
    if (v[0][0] == '[') { prctl(PR_SET_NAME, "kworker/0:3"); conecta(0); espera(); }
    espera();                         // agenda, sombra
}

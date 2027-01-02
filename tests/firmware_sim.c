/* Echte PIC-Firmware auf dem PC, serielle Schnittstelle an einem Dateideskriptor (pty).
   Aufruf: firmware_sim <fd>   stdin: "flow 6.0", "t1 45", "broken 1"                  */
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include "app.h"
#include "sim.h"
static void step(int n) { while (n--) { s_tick(); app_loop(); } }
int main(int argc, char **argv)
{
    int fd = atoi(argv[argc - 1]); char line[64], c, ctl_[64]; size_t n = 0, m = 0; struct timespec t = {0, 1000000};
    memset(s_ee, 0xFF, 256); pT1 = 30; pT2 = 20; pT3 = 62; app_init(); step(900);
    s_send("SET cp1 200"); step(99); s_send("SET csens 3"); step(99); s_send("SET cp2 620"); step(99);
    fcntl(fd, F_SETFL, O_NONBLOCK); fcntl(0, F_SETFL, O_NONBLOCK); s_outn = 0;
    for (;;) {
        ssize_t r;
        while (read(fd, &c, 1) == 1) { if (c == '\r' || c == '\n') { line[n] = 0; if (n) s_send(line); n = 0; } else if (n < 63) line[n++] = c; }
        while ((r = read(0, &c, 1)) == 1) { if (c == '\n') { ctl_[m] = 0; m = 0;
            if (!strncmp(ctl_, "flow ", 5)) pFlow = (float)atof(ctl_ + 5); if (!strncmp(ctl_, "t1 ", 3)) pT1 = (float)atof(ctl_ + 3);
            if (!strncmp(ctl_, "broken ", 7)) s_broken = (uint8_t)atoi(ctl_ + 7); } else if (m < 63) ctl_[m++] = c; }
        if (r == 0) return 0;
        step(1);
        if (s_outn) { if (write(fd, s_out, s_outn) < 0) { } s_outn = 0; }
        nanosleep(&t, 0);
    }
}

/* gleiche Zufallsfolge auf PC (32 Bit int) und AVR (16 Bit int): Ergebnis muss gleich sein */
#include <stdio.h>
#include <string.h>
#include "../src/app.h"
#include "sim.h"
static uint32_t sd = 12345, h = 2166136261UL;
static uint16_t rnd(uint16_t n) { sd = sd * 1103515245UL + 12345UL; return (uint16_t)((sd >> 16) % n); }
static void mix(int16_t v) { h = (h ^ (uint16_t)v) * 16777619UL; }
int main(void)
{
    uint16_t i, j; char b[24]; uint8_t k;
    memset(s_ee, 0xFF, 16); app_init();
    par[P_CALOK] = 1; par[P_MODE] = 1; val_set(R_RUN, RUN_SIM); ctl.clock_ok = 1;
    for (i = 0; i < 3000; i++) {
        k = (uint8_t)rnd(P_CR1);
        par[k] = (int16_t)(vdesc[k].mn + (int16_t)rnd((uint16_t)(vdesc[k].mx - vdesc[k].mn + 1)));
        for (k = 1; k <= 4; k++) T[k] = rnd(20) ? (int16_t)(rnd(1000) - 20) : BAD_T;
        flow = rnd(2) ? rnd(400) : 0; minute = rnd(1440); day = (uint8_t)(1 + rnd(7));
        for (j = 0; j < 1u + rnd(20); j++) { ctl_task_100ms(); clock_add(rnd(3)); }
        mix(ctl.p1); mix(ctl.p2); mix(ctl.state); mix(ctl.fault); mix(ctl.set); mix(ctl.slot); mix(ctl.k41); mix((int16_t)ctl.dis_s);
        mix(raw_to_t(rnd(8185), 1));
        k = (uint8_t)rnd(V_COUNT); fmt_val(b, vdesc[k].kind, val_get(k)); for (j = 0; b[j]; j++) mix(b[j]);
        io_pumps(ctl.p1, ctl.p2, (uint16_t)par[P_PINT]); for (j = 0; j < 50; j++) mix(io_tick_1ms((uint8_t)rnd(4))); io_alive();
        if (i % 1000 == 999) printf("%u %08lX\n", i, (unsigned long)h);
    }
    return 0;
}

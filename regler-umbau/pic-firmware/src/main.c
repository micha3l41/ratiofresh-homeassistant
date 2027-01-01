/* Ratiofresh 250 - neue Firmware fuer PIC18F4520, Platine novatec MDSL0729 */
#include "app.h"
static uint16_t t10, t100, t1000;
void app_init(void)
{
    hal_init();              /* zuerst: alle Ausgaenge aus */
    io_init();
    par_load();
    ctl_init();
    rtc_init();
    ui_init();
    t10 = t100 = t1000 = hal_ms();
}
void app_loop(void)
{
    uint16_t now = hal_ms();
    hal_wdt(); io_alive();
    io_task();
    ser_task();
    if ((uint16_t)(now - t10) >= 10u) { t10 = now; ui_task_10ms(); }
    if ((uint16_t)(now - t100) >= 100u) { t100 += 100u; if ((uint16_t)(now - t100) > 300u) t100 = now; rtc_task_100ms(); ctl_task_100ms(); }
    if ((uint16_t)(now - t1000) >= 1000u) { t1000 = now; ser_second(); }
}
#ifndef SIMULATION
void main(void) { app_init(); for (;;) app_loop(); }
#endif

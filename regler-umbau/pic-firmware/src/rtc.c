/* Uhrenbaustein PCF8583 unter dem PIC (I2C-Adresse A2h, Akku-gepuffert).
 * Benutzt werden nur Register 00h und 02h-06h, das RAM darin bleibt unberuehrt.
 * Nach Spannungsverlust startet der Baustein am 1. Januar, Jahr 0. Daran wird
 * eine ungueltige Uhr erkannt. Beim Stellen wird deshalb der 1. Juni gesetzt. */
#include "app.h"
uint8_t rtc_ok;                     /* Baustein antwortet und zaehlt      */
static uint8_t  r[7];
static uint8_t  lsec;
static uint16_t lms;

static uint8_t bcd(uint8_t v) { return (uint8_t)((uint8_t)(v >> 4) * 10u + (v & 15u)); }
static uint8_t tobcd(uint8_t v) { return (uint8_t)((uint8_t)((v / 10u) << 4) | (v % 10u)); }
static uint8_t rd(void)
{   /* 1 = gueltige Uhrzeit gelesen */
    if (!hal_pcf(0, r, 7, 1)) return 0;
    r[2] = bcd(r[2]); r[3] = bcd(r[3]); r[4] = bcd((uint8_t)(r[4] & 0x3Fu));
    if ((r[0] & 0xF4u) || r[2] > 59u || r[3] > 59u || r[4] > 23u || (r[6] >> 5) > 6u) return 0;
    if (!(r[6] & 0x1Fu) || !(r[5] & 0x3Fu)) return 0;   /* Monat/Tag 0: Bus liegt auf Masse */
    return (uint8_t)((r[5] & 0xC0u) || (r[6] & 0x1Fu) != 1u);
}
static void take(void)
{
    day = (uint8_t)((r[6] >> 5) + 1u);
    minute = (uint16_t)(r[4] * 60u + r[3]);
    second = r[2];
}
void rtc_init(void)
{
    rtc_ok = rd();
    if (rtc_ok) { take(); lsec = second; ctl.clock_ok = 1; }
    lms = hal_ms();
}
void rtc_set(void)
{   /* uebernimmt day, minute, second */
    r[0] = 0x80; hal_pcf(0, r, 1, 0);                   /* anhalten */
    r[1] = 0; r[2] = tobcd(second);
    r[3] = tobcd((uint8_t)(minute % 60u)); r[4] = tobcd((uint8_t)(minute / 60u));
    r[5] = 0x01; r[6] = (uint8_t)((uint8_t)((day - 1u) << 5) | 0x06u);
    hal_pcf(1, r + 1, 6, 0);
    r[0] = 0; hal_pcf(0, r, 1, 0);                      /* weiterzaehlen */
    rtc_ok = rd(); lsec = second; lms = hal_ms();
}
void rtc_task_100ms(void)
{
    uint16_t now = hal_ms();
    if (rtc_ok) {
        if (rd()) {
            uint8_t s = (uint8_t)(r[2] - lsec);
            if (r[2] < lsec) s = (uint8_t)(s + 60u);
            if (s) {
                clock_add(s);
                lsec = r[2]; lms = now;
                take();
            }
        }
        if ((uint16_t)(now - lms) < 3000u) return;
        rtc_ok = 0;                                     /* steht oder fehlt: intern weiter */
    }
    while ((uint16_t)(now - lms) >= 1000u) { lms += 1000u; clock_add(1); }
}

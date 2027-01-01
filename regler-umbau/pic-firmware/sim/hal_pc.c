/* Ersatz-Hardware fuer den PC: Zeit, EEPROM, LCD, seriell, Hydraulikmodell */
#include <string.h>
#include "../src/app.h"
#include "sim.h"
uint32_t s_ms; uint8_t s_keys, s_e = 3, s_k41, s_red, s_l3, s_mux, s_hang;
uint8_t s_ee[256]; char s_lcd[2][17]; static uint8_t lr, lc;
char s_out[9000]; uint16_t s_outn; static char in[256]; static uint16_t inh, intl;
uint32_t s_on1, s_on2, s_eew; uint8_t s_o1, s_o2; uint8_t s_broken;
float pT1 = 30, pT2 = 25, pT3 = 65, pT4 = 30, pFlow, pCold = 12; static float pulse; 
static float avg1, avg2;
void hal_init(void) { }
void hal_wdt(void) { }
uint16_t hal_ms(void) { return (uint16_t)s_ms; }
/* PCF8583 nachgebildet: BCD-Zaehler, Startzustand wie nach Spannungsverlust */
uint8_t s_pcf[256] = {0, 0, 0, 0, 0, 0x01, 0x01}; uint8_t s_pcf_weg;
uint8_t hal_pcf(uint8_t reg, uint8_t *b, uint8_t n, uint8_t rd)
{
    if (s_pcf_weg) { if (rd) memset(b, 0xFF, n); return 0; }
    while (n--) { if (rd) *b++ = s_pcf[reg++]; else s_pcf[reg++] = *b++; }
    return 1;
}
static uint8_t inc(uint8_t *p, uint8_t mask, uint8_t end)
{   /* BCD +1, 1 = Ueberlauf */
    uint8_t v = (uint8_t)(*p & mask), k = (uint8_t)(*p & (uint8_t)~mask);
    v = (uint8_t)((v & 15) == 9 ? (v & 0xF0) + 16 : v + 1);
    if (v == end) { *p = k; return 1; }
    *p = (uint8_t)(k | v); return 0;
}
static void pcf_second(void)
{
    if (s_pcf[0] & 0x80) return;
    if (inc(s_pcf + 2, 0xFF, 0x60) && inc(s_pcf + 3, 0xFF, 0x60) && inc(s_pcf + 4, 0x3F, 0x24)) {
        uint8_t w = (uint8_t)(s_pcf[6] >> 5); w = (uint8_t)(w == 6 ? 0 : w + 1);
        s_pcf[6] = (uint8_t)((w << 5) | (s_pcf[6] & 31));
        if (inc(s_pcf + 5, 0x3F, 0x31)) { s_pcf[5] |= 1; if (inc(s_pcf + 6, 0x1F, 0x13)) { s_pcf[6] |= 1; s_pcf[5] = (uint8_t)(s_pcf[5] + 0x40); } }
    }
}
void hal_mux(uint8_t t) { s_mux = t; }
static float raw_of(float t) { return 900.0f + 65.0f * t; }          /* "echte" Kennlinie */
uint16_t hal_adc8(void)
{
    float t = s_mux == 1 ? pT1 : s_mux == 2 ? pT2 : s_mux == 3 ? pT3 : pT4;
    if (s_broken == s_mux) return 8184;
    return (uint16_t)raw_of(t);
}
uint8_t hal_keys(void) { return s_keys; }
uint8_t hal_e(void) { return s_e; }
uint8_t s_pwmon; void hal_pwm(uint8_t o) { s_pwmon = o; }
void hal_k41(uint8_t o) { s_k41 = o; }
void hal_led_red(uint8_t o) { s_red = o; }
void hal_led3(uint8_t o) { s_l3 = o; }
void hal_irq_off(void) { }
void hal_irq_on(void) { }
void hal_lcd_init(void) { memset(s_lcd, ' ', sizeof s_lcd); s_lcd[0][16] = s_lcd[1][16] = 0; }
void hal_lcd_goto(uint8_t r, uint8_t c) { lr = r; lc = c; }
void hal_lcd_data(uint8_t c) { if (lc < 16) s_lcd[lr][lc++] = (char)(c == 0xDF ? '\'' : c); }
int16_t hal_rx(void) { int16_t c; if (inh == intl) return -1; c = (uint8_t)in[intl]; intl = (uint16_t)((intl + 1) % 256); return c; }
void hal_tx(uint8_t c) { if (s_outn < sizeof s_out - 1) { s_out[s_outn++] = (char)c; s_out[s_outn] = 0; } }
void s_send(const char *t) { while (*t) { in[inh] = *t++; inh = (uint16_t)((inh + 1) % 256); } in[inh] = '\n'; inh = (uint16_t)((inh + 1) % 256); }
uint8_t hal_ee_read(uint8_t a) { return s_ee[a]; }
void hal_ee_write(uint8_t a, uint8_t v) { if (s_ee[a] != v) { s_ee[a] = v; s_eew++; } }
void s_tick(void)
{
    uint8_t r;
    s_ms++;
    if (s_ms % 1000 == 0) pcf_second();
    pulse += pFlow * 35.0f / 60000.0f;
    if (pulse >= 1) pulse -= 1;
    s_e = (uint8_t)(pFlow > 0 && pulse < 0.4f ? 2 : 3);
    r = io_tick_1ms(s_e); s_o1 = r & 1; s_o2 = (r >> 1) & 1; s_on1 += s_o1; s_on2 += s_o2;
    avg1 += ((float)s_o1 * 100 - avg1) / 400; avg2 += ((float)s_o2 * 100 - avg2) / 400;
    if (s_ms % 10 == 0) {       /* Modell: Primaerstrom ~ Leistung, Waermetauscher mit Traegheit */
        float pw = !s_pwmon || pwm1 < 30 ? 0 : pwm1 > 237 ? 100 : pwm1 < 38 ? 8 : (pwm1 - 38) * .46f + 8;
        float q1 = (avg1 + pw) * 0.30f, circ = avg2 * 0.03f, q = pFlow + circ;            /* l/min */
        float tin = pFlow > 0 ? (pFlow * pCold + circ * pT2) / (q + .001f) : pT2, tgt, a;
        pT4 += (q1 > 0.3f ? (pT3 - pT4) * 0.01f : (25 - pT4) * 0.00002f);
        if (q > 0.2f) {
            float eff = q1 / (q1 + 0.55f * q + 0.01f); if (eff > .97f) eff = .97f;
            tgt = tin + (pT4 - tin) * eff; a = 0.01f / 2.5f; pT1 += (tgt - pT1) * a;
        } else { pT1 += (pT4 - pT1) * (q1 > 0.3f ? 0.0008f : 0) + (25 - pT1) * 0.000015f; }
        if (circ > 0.2f) pT2 += ((pT1 - 6) - pT2) * 0.0003f; else pT2 += (22 - pT2) * 0.00002f;
        if (pFlow > 0) pT2 += (pCold - pT2) * 0.002f;
    }
}

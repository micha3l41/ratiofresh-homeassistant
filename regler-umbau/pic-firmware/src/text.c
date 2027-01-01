#include "app.h"
const char * const fault_txt[7] = {"ok", "Kalibrierung!", "Fuehler T1", "Fuehler T2", "WW zu heiss", "Speicher kalt", "Desinfektion"};
const char * const state_txt[7] = {"AUS", "BEREIT", "ZAPFEN", "STANDBY", "ZIRK", "DESINF", "TEST"};
static const char * const days[8] = {"tgl", "Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"};
static uint8_t cpy(char *b, const char *s) { uint8_t n = 0; while (s[n]) { b[n] = s[n]; n++; } b[n] = 0; return n; }
uint8_t fmt_int(char *b, int16_t v)
{
    char t[6]; uint8_t n = 0, k = 0; uint16_t u;
    if (v < 0) { b[n++] = '-'; u = (uint16_t)-v; } else u = (uint16_t)v;
    do { t[k++] = (char)('0' + u % 10u); u /= 10u; } while (u);
    while (k) b[n++] = t[--k];
    b[n] = 0;
    return n;
}
uint8_t fmt_t10(char *b, int16_t v)
{
    uint8_t n = 0;
    if (v == BAD_T) return cpy(b, "---");
    if (v < 0) { b[n++] = '-'; v = (int16_t)-v; }
    n = (uint8_t)(n + fmt_int(b + n, (int16_t)(v / 10)));
    b[n++] = '.'; b[n++] = (char)('0' + v % 10); b[n] = 0;
    return n;
}
static uint8_t dig2(char *b, uint8_t v) { b[0] = (char)('0' + v / 10u); b[1] = (char)('0' + v % 10u); return 2; }
/* Texte fuer 0/1/2 ab K_OFFAUTO und Einheiten, Reihenfolge wie enum K_... */
static const char * const unit[K_RO + 1] = {"", "\xDF" "C", " %", " K", " min", "", " l/min", " ms", " s",
    "\xDF" "C", " l/min", "AUS", "dauernd", "", "AUS", "nein", "Normal", "AUS", ""};
static const char * const one_[K_RO + 1] = {"", "", "", "", "", "", "", "", "", "", "", "AUTO", "Zeit", "", "AUTO", "JA", "Test", "EIN", ""};
uint8_t fmt_val(char *b, uint8_t k, int16_t v)
{
    uint8_t n;
    if (k == K_DAY) return cpy(b, days[v]);
    if (k == K_CLK) {
        uint8_t h = (uint8_t)((uint16_t)v / 60u);
        dig2(b, h); b[2] = ':'; dig2(b + 3, (uint8_t)((uint16_t)v % 60u)); b[5] = 0;
        return 5;
    }
    if (k >= K_OFFAUTO && k < K_RO) {
        if (v > 1) return cpy(b, k == K_RUN ? "Simulation" : k == K_OFFAUTO ? (v > 2 ? "EIN/AUS" : "PWM") : "EIN");
        return cpy(b, v ? one_[k] : unit[k]);
    }
    n = (k == K_C10 || k == K_L10) ? fmt_t10(b, v) : fmt_int(b, v);
    return (uint8_t)(n + cpy(b + n, unit[k]));
}

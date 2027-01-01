/* Serielle Schnittstelle 19200 8N1, Zeilen mit CR oder LF
 *   ?                Hilfe              GET ALL | GET ww
 *   SET ww 47        Wert setzen        S        Statuszeile sofort
 * Optional *HH am Zeilenende: XOR aller Zeichen davor. Ist sie vorhanden,
 * muss sie stimmen. Ausgaben tragen sie immer.                            */
#include "app.h"
static char  buf[41];
static uint8_t len, ovf, sec;
static uint8_t x;
static uint8_t dump = 255;

static void ch(char c) { x ^= (uint8_t)c; hal_tx((uint8_t)c); }
static void str(const char *s) { while (*s) ch(*s++); }
static void num(int16_t v) { char b[8]; fmt_int(b, v); str(b); }
static void hex(uint8_t h) { hal_tx((uint8_t)"0123456789ABCDEF"[h]); }
static void begin(void) { x = 0; }
static void end(void)
{
    uint8_t s = x;
    hal_tx('*'); hex((uint8_t)(s >> 4)); hex((uint8_t)(s & 15u)); hal_tx('\r'); hal_tx('\n');
}
static void kv(const char *k, int16_t v) { ch(','); str(k); ch('='); num(v); }
static void kt(const char *k, int16_t v)
{   /* Temperaturen in 0,1 Grad, err = Fuehlerfehler */
    ch(','); str(k); ch('='); if (v == BAD_T) str("err"); else { char b[8]; fmt_t10(b, v); str(b); }
}
static void status(void)
{
    char b[8];
    begin(); str("$S");
    kv("run", ctl.run); kv("mode", par[P_MODE]); ch(','); str("st="); str(state_txt[ctl.state]);
    kv("err", ctl.fault); kt("set", ctl.set); kt("t1", T[1]); kt("t2", T[2]); kt("t3", T[3]); kt("t4", T[4]);
    kt("fl", (int16_t)flow); kv("p1", ctl.p1); kv("p2", ctl.p2); kv("k41", ctl.k41); kv("slot", ctl.slot);
    kv("day", day); ch(','); str("time="); fmt_val(b, K_CLK, (int16_t)minute); str(b); kv("clk", ctl.clock_ok); kv("cal", par[P_CALOK]);
    end();
}
static void one(uint8_t i)
{
    begin(); str("$V,"); str(vdesc[i].key); ch('='); num(val_get(i));
    ch(','); num(vdesc[i].mn); ch(','); num(vdesc[i].mx); end();
}
static void reply(uint8_t e)
{
    static const char * const t[5] = {"OK", "ERR,unbekannt", "ERR,bereich", "ERR,gesperrt", "ERR,kalibrierung"};
    begin(); ch('$'); str(t[e]); end();
}
static uint8_t same(const char *p, const char *w)
{   /* Gross/klein egal, Woerter enden mit 0 */
    for (;; p++, w++) {
        char c = *p;
        if (c >= 'A' && c <= 'Z') c = (char)(c + 32);
        if (c != *w) return 0;
        if (!c) return 1;
    }
}
static uint8_t find(const char *p)
{
    uint8_t i;
    for (i = 0; i < V_COUNT; i++) if (same(p, vdesc[i].key)) return i;
    return 255;
}
static uint8_t hv(char c)
{
    if (c >= 'a') c = (char)(c - 32);
    if (c >= 'A' && c <= 'F') return (uint8_t)(c - 'A' + 10);
    if (c >= '0' && c <= '9') return (uint8_t)(c - '0');
    return 255;
}
static uint8_t number(const char *p, int16_t *v)
{
    int16_t r = 0; uint8_t neg = 0;
    if (*p == '-') { neg = 1; p++; }
    if (!*p) return 0;
    for (; *p; p++) {
        if (*p < '0' || *p > '9' || r > 3275) return 0;
        r = (int16_t)(r * 10 + (*p - '0'));
    }
    *v = neg ? (int16_t)-r : r;
    return 1;
}
static void msg(const char *t) { begin(); str(t); end(); }
static void exec(void)
{
    static char *w[3];
    uint8_t i, n = 0, k;
    int16_t v;
    buf[len] = 0;
    if (len >= 3u && buf[len - 3u] == '*') {
        uint8_t c = 0, a = hv(buf[len - 2u]), b = hv(buf[len - 1u]);
        len = (uint8_t)(len - 3u);
        for (i = 0; i < len; i++) c ^= (uint8_t)buf[i];
        if (a > 15u || b > 15u || c != (uint8_t)((a << 4) | b)) { msg("$ERR,pruefsumme"); return; }
        buf[len] = 0;
    }
    k = 0;                                              /* k = mitten im Wort */
    for (i = 0; i < len; i++) {
        if (buf[i] == ' ') { buf[i] = 0; k = 0; }
        else if (!k) { if (n >= 3u) { reply(E_KEY); return; } w[n++] = &buf[i]; k = 1; }
    }
    if (n == 0u) return;
    if (n == 1u) {
        if (same(w[0], "?")) msg("$H,GET ALL | GET key | SET key wert | S   v" FW_VERSION);
        else if (same(w[0], "s")) status();
        else reply(E_KEY);
        return;
    }
    k = find(w[1]);
    if (n == 2u && same(w[0], "get")) {
        if (same(w[1], "all")) dump = 0;
        else if (k == 255u) reply(E_KEY);
        else one(k);
        return;
    }
    if (n == 3u && same(w[0], "set") && k != 255u) {
        reply(number(w[2], &v) ? val_set(k, v) : E_RANGE);
        return;
    }
    reply(E_KEY);
}
void ser_task(void)
{
    int16_t c;
    while ((c = hal_rx()) >= 0) {
        if (c == '\r' || c == '\n') {
            if (ovf) { begin(); str("$ERR,zu lang"); end(); } else if (len) exec();
            len = 0; ovf = 0;
        } else if (c < 32 || c > 126) { ovf = 1; }      /* Stoerung: Zeile verwerfen */
        else if (len < 40u) buf[len++] = (char)c;
        else ovf = 1;
    }
    if (dump < V_COUNT) one(dump++); else dump = 255;   /* eine Zeile je Durchlauf */
}
void ser_second(void)
{
    if (++sec >= (uint8_t)par[P_RSINT]) { sec = 0; if (dump == 255u) status(); }
}

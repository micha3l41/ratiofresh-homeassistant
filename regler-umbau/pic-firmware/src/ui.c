/* Anzeige 2x16 und drei Tasten
 * links/rechts: blaettern, beim Aendern minus/plus (halten = schnell)
 * Mitte kurz: hinein / aendern / speichern   Mitte lang: zurueck / verwerfen */
#include "app.h"
static char scr[2][17], old[2][17];
static uint8_t level, page, grp, item, err, kdb, klast, kstate, longdone;
static uint16_t khold, tmo, blink;
static int16_t edit;
#define GROUPS 9u
static const char * const gname[GROUPS] = {"Warmwasser", "Zirkulation", "Desinfektion", "Uhrzeit",
    "Test/Simulation", "Kalibrierung", "Service", "Adaption", "Werkseinstell."};
static const uint8_t gfirst[GROUPS] = {P_MODE, P_P2M, P_DMODE, R_DAY, R_RUN, R_CSENS, P_LIM, P_A1, R_DEF};
static const uint8_t glast[GROUPS]  = {P_MAXL, P_E3B, P_DRISE, R_TIME, R_SFL, R_CP2, P_OF4, P_A10, R_DEF};

static void line(uint8_t r, const char *s)
{
    uint8_t i = 0;
    while (i < 16u && s[i]) { scr[r][i] = s[i]; i++; }
    while (i < 16u) scr[r][i++] = ' ';
}
static void at(uint8_t r, uint8_t c, const char *s) { while (*s && c < 16u) scr[r][c++] = *s++; }
static char tb[18];
/* Zahl rechtsbuendig bis Spalte e; t10 = eine Nachkommastelle */
static void num(uint8_t r, uint8_t e, int16_t v, uint8_t t10)
{
    uint8_t n = t10 ? fmt_t10(tb, v) : fmt_int(tb, v);
    at(r, (uint8_t)(e + 1u - n), tb);
}
static const char *mode_txt(void)
{
    if (ctl.run) return ctl.run == RUN_TEST ? "TEST" : "SIM";
    if (!par[P_CALOK]) return "KAL!";
    return par[P_MODE] ? "AUTO" : "AUS";
}
static void draw(void)
{
    const char *a = "", *b = "";
    if (level == 0u) {
        if (page == 0u)      { a = "WW      S"; b = "P1   %     l/min"; }
        else if (page == 1u) { a = "Zirk      P2   %"; b = "Sp      VL"; }
        else if (page == 2u) { b = fault_txt[ctl.fault]; }
        else { a = "Ratiofresh v" FW_VERSION; b = rtc_ok ? "Uhr-IC ok" : "Uhr-IC steht"; }
    } else if (level == 1u) { a = "Menue"; b = ">"; }
    else { a = vdesc[item].label; if (level == 3u) b = err ? "Nicht erlaubt" : "-              +"; }
    line(0, a); line(1, b);
    if (level == 0u) {
        if (page == 0u) {
            num(0, 6, T[1], 1); num(0, 10, ctl.set / 10, 0); at(0, 12, mode_txt());
            num(1, 4, ctl.p1, 0); num(1, 10, (int16_t)flow, 1);
        } else if (page == 1u) {
            num(0, 8, T[2], 1); num(0, 14, ctl.p2, 0); num(1, 6, T[3], 1); num(1, 15, T[4], 1);
        } else if (page == 2u) {
            fmt_val(tb, K_DAY, day); at(0, 0, tb); fmt_val(tb, K_CLK, (int16_t)minute); at(0, 3, tb);
            at(0, 8, ctl.clock_ok ? " " : "?"); at(0, 9, state_txt[ctl.state]);
        }
    } else if (level == 1u) at(1, 1, gname[grp]);
    else if (!err && (level == 2u || blink < 70u)) {
        fmt_val(tb, vdesc[item].kind, level == 3u ? edit : val_get(item)); at(1, 3, tb);
    }
}
static void flush(void)
{
    uint8_t r, c, pos = 255;
    for (r = 0; r < 2u; r++) for (c = 0; c < 16u; c++) if (scr[r][c] != old[r][c]) {
        uint8_t p = (uint8_t)(r * 16u + c);
        if (p != pos || c == 0u) hal_lcd_goto(r, c);
        hal_lcd_data((uint8_t)scr[r][c]); old[r][c] = scr[r][c]; pos = (uint8_t)(p + 1u);
    }
}
void ui_init(void)
{
    uint8_t c;
    hal_lcd_init();
    for (c = 0; c < 16u; c++) { old[0][c] = ' '; old[1][c] = ' '; }
    level = 0; page = 0; grp = 0; item = 0; err = 0; kdb = 0; klast = 0; kstate = 0; longdone = 0;
    khold = 0; tmo = 0; blink = 0;
}
static void move(int8_t d, uint8_t fast)
{
    if (level == 0u) page = (uint8_t)((page + (d > 0 ? 1u : 3u)) & 3u);
    else if (level == 1u) grp = (uint8_t)((grp + (d > 0 ? 1u : GROUPS - 1u)) % GROUPS);
    else if (level == 2u) {
        if (d > 0) item = (item >= glast[grp]) ? gfirst[grp] : (uint8_t)(item + 1u);
        else item = (item <= gfirst[grp]) ? glast[grp] : (uint8_t)(item - 1u);
    } else if (!err) {
        int16_t st = 1, v;
        uint8_t k = vdesc[item].kind;
        if (k == K_CLK) st = (item == R_TIME) ? 1 : 10;
        if (k == K_MS) st = 20;
        if (fast && (k == K_C10 || k == K_L10 || k == K_MIN || k == K_INT || k == K_PC)) st = 5;
        if (fast && item == R_TIME) st = 10;
        v = (int16_t)(d > 0 ? edit + st : edit - st);      /* aenderbare Werte bleiben unter 1500 */
        if (v > vdesc[item].mx) v = vdesc[item].mx;
        if (v < vdesc[item].mn) v = vdesc[item].mn;
        edit = (int16_t)v;
    }
}
static void press(void)
{
    if (level == 0u) { level = 1; grp = 0; }
    else if (level == 1u) { level = 2; item = gfirst[grp]; }
    else if (level == 2u) { if (vdesc[item].kind != K_RO) { edit = val_get(item); level = 3; err = 0; } }
    else if (err) { err = 0; level = 2; }
    else { err = val_set(item, edit); if (!err) level = 2; }
}
void ui_task_10ms(void)
{
    static uint8_t div;
    uint8_t k = hal_keys();
    if (k != klast) { klast = k; kdb = 0; }
    else if (kdb < 3u) { if (++kdb == 3u && k != kstate) {
        uint8_t rel = (uint8_t)(kstate & (uint8_t)~k), dn = (uint8_t)(k & (uint8_t)~kstate);
        kstate = k; khold = 0; activity(); tmo = 0;
        if (dn == KEY_L) move(-1, 0);
        if (dn == KEY_R) move(1, 0);
        if (dn == KEY_M) longdone = 0;
        if (rel == KEY_M && !longdone) press();
    } }
    if (kstate) {
        if (khold < 1000u) khold++;
        tmo = 0;
        if (kstate == KEY_M && khold == 80u) { longdone = 1; err = 0; if (level) level--; }
        if ((kstate == KEY_L || kstate == KEY_R) && level == 3u && khold > 50u) {
            static uint8_t rep;
            if (++rep >= 10u) { rep = 0; move((int8_t)(kstate == KEY_R ? 1 : -1), (uint8_t)(khold > 250u)); }
        }
    } else if (level && ++tmo > 12000u) { level = 0; page = 0; err = 0; }    /* 2 min */
    if (++blink >= 100u) blink = 0;
    if (kstate & (KEY_L | KEY_R)) blink = 0;
    if (++div >= 10u) { div = 0; draw(); flush(); }
}

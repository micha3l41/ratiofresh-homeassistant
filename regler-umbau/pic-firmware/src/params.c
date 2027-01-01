#include "app.h"
const vdesc_t vdesc[V_COUNT] = {
/* key      Text (max 16)        min   max   Vorgabe  Art */
{"mode",   "Betriebsart",        0,    1,    0, K_OFFAUTO},
{"p1m",    "Pumpe 1 WW",         0,    3,    1, K_OFFAUTO},
{"ww",     "Warmwasser Soll",   25,   60,   47, K_C},
{"zvl",    "Zirk. Vorlauf",     25,   60,   40, K_C},
{"sby",    "Standby",           10,   60,   42, K_C},
{"p1min",  "P1 Minimum",        10,   70,   10, K_PC},
{"maxl",   "Max. Zapfung",      10,   80,   20, K_L},
{"p1n",    "P1 Nachlauf",        0,   10,    2, K_MIN},
{"p2m",    "Pumpe 2 Zirk.",      0,    1,    1, K_OFFAUTO},
{"cmode",  "Zirk. Modus",        0,    1,    0, K_DZ},
{"rlmax",  "Ruecklauf max",      5,   60,   35, K_C},
{"gap",    "Abstand VL-RL",      5,   25,   10, K_K},
{"follow", "Nachlauf",           0,  255,   10, K_MIN},
{"p2min",  "P2 Minimum",        10,   70,   10, K_PC},
{"w1a",    "Mo-Fr 1 Ein",        0, 1440,    0, K_CLK},
{"w1b",    "Mo-Fr 1 Aus",        0, 1440,    0, K_CLK},
{"w2a",    "Mo-Fr 2 Ein",        0, 1440,    0, K_CLK},
{"w2b",    "Mo-Fr 2 Aus",        0, 1440,    0, K_CLK},
{"w3a",    "Mo-Fr 3 Ein",        0, 1440,    0, K_CLK},
{"w3b",    "Mo-Fr 3 Aus",        0, 1440,    0, K_CLK},
{"e1a",    "Sa-So 1 Ein",        0, 1440,    0, K_CLK},
{"e1b",    "Sa-So 1 Aus",        0, 1440,    0, K_CLK},
{"e2a",    "Sa-So 2 Ein",        0, 1440,    0, K_CLK},
{"e2b",    "Sa-So 2 Aus",        0, 1440,    0, K_CLK},
{"e3a",    "Sa-So 3 Ein",        0, 1440,    0, K_CLK},
{"e3b",    "Sa-So 3 Aus",        0, 1440,    0, K_CLK},
{"dmode",  "Desinfektion",       0,    2,    0, K_DMODE},
{"dday",   "Starttag",           0,    7,    7, K_DAY},
{"dtime",  "Startzeit",          0, 1430, 1380, K_CLK},
{"dtemp",  "Solltemperatur",    55,   70,   65, K_C},
{"ddur",   "Dauer",              1,   60,   20, K_MIN},
{"drise",  "Nachheizen ab +",    5,   15,   10, K_K},
{"lim",    "WW Abschaltung",    45,   70,   60, K_C},
{"primf",  "Primaerfaktor",      0,  100,   20, K_INT},
{"kpz",    "Kp Zirkulation",     1,   10,    5, K_K},
{"kpv",    "Kp Warmwasser",      1,   50,    5, K_K},
{"imp",    "Impulse/Liter",      1,  240,   35, K_INT},
{"fin",    "Zaehler an E",       1,    2,    1, K_INT},
{"pint",   "Pumpenintervall",  200,  600,  200, K_MS},
{"rsint",  "RS232 Intervall",    1,  255,    3, K_S},
{"of1",    "Korrektur T1",    -100,  100,    0, K_C10},
{"of2",    "Korrektur T2",    -100,  100,    0, K_C10},
{"of3",    "Korrektur T3",    -100,  100,    0, K_C10},
{"of4",    "Korrektur T4",    -100,  100,    0, K_C10},
{"a1",     "Adaption 1",         5,   90,    8, K_PC},
{"a2",     "Adaption 2",         5,   90,   15, K_PC},
{"a3",     "Adaption 3",         5,   90,   22, K_PC},
{"a4",     "Adaption 4",         5,   90,   29, K_PC},
{"a5",     "Adaption 5",         5,   90,   36, K_PC},
{"a6",     "Adaption 6",         5,   90,   43, K_PC},
{"a7",     "Adaption 7",         5,   90,   50, K_PC},
{"a8",     "Adaption 8",         5,   90,   57, K_PC},
{"a9",     "Adaption 9",         5,   90,   64, K_PC},
{"a10",    "Adaption 10",        5,   90,   71, K_PC},
{"cr1",    "Kal. Rohwert 1",     0, 8184, 1000, K_RO},
{"ct1",    "Kal. Temp 1",     -200, 1200,    0, K_RO},
{"cr2",    "Kal. Rohwert 2",     0, 8184, 7000, K_RO},
{"ct2",    "Kal. Temp 2",     -200, 1200, 1000, K_RO},
{"calok",  "Kalibriert",         0,    1,    0, K_RO},
/* ---- nur RAM ---- */
{"run",    "Betrieb/Test",       0,    2,    0, K_RUN},
{"tp1",    "Test Pumpe 1",       0,  100,    0, K_PC},
{"tp2",    "Test Pumpe 2",       0,  100,    0, K_PC},
{"tk41",   "Test Relais K41",    0,    1,    0, K_ONOFF},
{"tlr",    "Test LED rot",       0,    1,    0, K_ONOFF},
{"tl3",    "Test LED gruen3",    0,    1,    0, K_ONOFF},
{"raw1",   "Rohwert T1",         0, 8184,    0, K_RO},
{"raw2",   "Rohwert T2",         0, 8184,    0, K_RO},
{"raw3",   "Rohwert T3",         0, 8184,    0, K_RO},
{"raw4",   "Rohwert T4",         0, 8184,    0, K_RO},
{"e1",     "Impulse E1",         0, 32767,   0, K_RO},
{"e2",     "Impulse E2",         0, 32767,   0, K_RO},
{"st1",    "Sim T1 WW",          0, 1000,  400, K_C10},
{"st2",    "Sim T2 Zirk",        0, 1000,  300, K_C10},
{"st3",    "Sim T3 Speicher",    0, 1000,  650, K_C10},
{"st4",    "Sim T4 Vorlauf",     0, 1000,  600, K_C10},
{"sfl",    "Sim Zapfung",        0,  400,    0, K_L10},
{"day",    "Wochentag",          1,    7,    1, K_DAY},
{"time",   "Uhrzeit",            0, 1439,    0, K_CLK},
{"csens",  "Kal. Fuehler T",     1,    4,    2, K_INT},
{"cp1",    "Punkt 1 kalt",       0,  600,  200, K_C10},
{"cp2",    "Punkt 2 warm",     200, 1000,  600, K_C10},
{"def",    "Werkseinstell.",     0,    1,    0, K_YES}
};
int16_t par[P_COUNT];
static uint8_t def_flag, cal_have;

/* EEPROM: zwei gleiche Bloecke, je Kennung + Werte + Pruefsumme */
#define MAGIC 0xA2u
/* p1n kam spaeter dazu und liegt hinter den Bloecken (Wert + Kehrwert), damit
   Einstellungen und Kalibrierung aelterer Versionen gueltig bleiben */
#define BLK   (1u + 2u * (P_COUNT - 1u) + 2u)
#define EXT   ((uint8_t)(2u * BLK))
typedef char ee_passt[(2u * BLK + 2u <= 256u) ? 1 : -1];

static uint8_t ea, s1, s2;
static void sum(uint8_t d) { s1 += d; s2 += s1; }       /* Fletcher-Pruefsumme */
static uint8_t eg(void) { uint8_t d = hal_ee_read(ea++); sum(d); return d; }
static void ep(uint8_t d) { hal_ee_write(ea++, d); sum(d); }
static uint8_t blk_read(uint8_t base)
{
    uint8_t i, lo;
    ea = base; s1 = 0; s2 = 1;
    if (eg() != MAGIC) return 0;
    for (i = 0; i < P_COUNT; i++) {
        if (i == P_P1N) continue;
        lo = eg();
        par[i] = (int16_t)(((uint16_t)eg() << 8) | lo);
        if (par[i] < vdesc[i].mn || par[i] > vdesc[i].mx) return 0;
    }
    i = s1; lo = s2;
    return (uint8_t)(hal_ee_read(ea++) == i && hal_ee_read(ea) == lo);
}
static void blk_write(uint8_t base)
{
    uint8_t i;
    ea = base; s1 = 0; s2 = 1;
    ep(MAGIC);
    for (i = 0; i < P_COUNT; i++) if (i != P_P1N) { ep((uint8_t)((uint16_t)par[i] & 0xFFu)); ep((uint8_t)((uint16_t)par[i] >> 8)); }
    hal_ee_write(ea++, s1); hal_ee_write(ea, s2);
}
static void par_save(void) { uint8_t i; blk_write(0); blk_write((uint8_t)BLK); i = (uint8_t)par[P_P1N]; hal_ee_write(EXT, i); hal_ee_write(EXT + 1u, (uint8_t)~i); }
void par_defaults(void)
{
    uint8_t i;
    cal_have = 0;
    for (i = 0; i < P_COUNT; i++) par[i] = vdesc[i].df;
    par_save();
}
void par_load(void)
{
    uint8_t n = hal_ee_read(EXT);
    def_flag = 0;
    par[P_P1N] = (n <= 10u && (uint8_t)~hal_ee_read(EXT + 1u) == n) ? n : 2;
    if (blk_read(0)) return;
    if (blk_read((uint8_t)BLK)) { blk_write(0); return; }
    par_defaults(); def_flag = 1;
}
uint8_t par_from_default(void) { return def_flag; }

static uint8_t calibrate(uint8_t pt, int16_t t)
{   /* Rohwert des gewaehlten Fuehlers zur eingegebenen Temperatur merken */
    uint8_t s = (uint8_t)val_get(R_CSENS);
    int16_t r = (int16_t)rawv[s];
    if (r < 64 || r > 8120) return E_CAL;
    if (pt == 1u) { par[P_CR1] = r; par[P_CT1] = (int16_t)(t - par[P_OF1 + s - 1u]); }
    else          { par[P_CR2] = r; par[P_CT2] = (int16_t)(t - par[P_OF1 + s - 1u]); }
    /* gueltig erst, wenn beide Punkte weit genug auseinander liegen */
    {
        int16_t dr = (int16_t)(par[P_CR2] - par[P_CR1]);
        int16_t dt = (int16_t)(par[P_CT2] - par[P_CT1]);
        cal_have |= pt;
        if (dr < 0) dr = (int16_t)-dr;
        par[P_CALOK] = (int16_t)((cal_have == 3u || par[P_CALOK]) && dr >= 400 && dt >= 150);
        if (cal_have == 3u && !par[P_CALOK]) { par_save(); return E_CAL; }
    }
    par_save();
    return OK_;
}
uint16_t umuldiv(uint16_t a, uint16_t b, uint16_t c)
{   /* a*b/c bitweise: spart die 32-Bit-Bibliothek des Compilers */
    uint32_t p = 0;
    uint16_t m = 0;
    uint8_t i, h;
    for (i = 0; i < 16u; i++) { p <<= 1; if (b & 0x8000u) p += a; b <<= 1; }
    for (i = 0; i < 32u; i++) {
        h = (uint8_t)((m & 0x8000u) != 0u);
        m <<= 1; if (p & 0x80000000UL) m |= 1u;
        p <<= 1;
        if (h || m >= c) { m -= c; p |= 1u; }
    }
    return (uint16_t)p;
}
int16_t muldiv(int16_t a, int16_t b, int16_t c)
{
    uint8_t n = 0;
    uint16_t r;
    if (a < 0) { a = (int16_t)-a; n ^= 1u; }
    if (b < 0) { b = (int16_t)-b; n ^= 1u; }
    if (c < 0) { c = (int16_t)-c; n ^= 1u; }
    r = umuldiv((uint16_t)a, (uint16_t)b, (uint16_t)c);
    return n ? (int16_t)-(int16_t)r : (int16_t)r;
}
int16_t p10(uint8_t i) { return (int16_t)(par[i] * 10); }
int16_t val_get(uint8_t i)
{
    if (i < P_COUNT) return par[i];
    switch (i) {
    case R_RUN:  return ctl.run;
    case R_RAW1: case R_RAW2: case R_RAW3: case R_RAW4: return (int16_t)rawv[i - R_RAW1 + 1u];
    case R_E1:   return (int16_t)(ecount[0] & 0x7FFFu);
    case R_E2:   return (int16_t)(ecount[1] & 0x7FFFu);
    case R_DAY:  return day;
    case R_TIME: return (int16_t)minute;
    default:     return rt[i - P_COUNT];
    }
}
uint8_t val_set(uint8_t i, int16_t v)
{
    if (i >= V_COUNT) return E_KEY;
    if (vdesc[i].kind == K_RO) return E_LOCK;
    if (v < vdesc[i].mn || v > vdesc[i].mx) return E_RANGE;
    activity();
    if (i < P_COUNT) {
        if (i >= P_A1 && i <= P_A10) {      /* Werte muessen ansteigen */
            if (i > P_A1 && v <= par[i - 1u]) return E_RANGE;
            if (i < P_A10 && v >= par[i + 1u]) return E_RANGE;
        }
        if (i == P_WW && v + 3 > par[P_LIM]) return E_RANGE;
        if (i == P_LIM && v < par[P_WW] + 3) return E_RANGE;
        if (i == P_MODE && v && !par[P_CALOK]) return E_CAL;
        if (par[i] != v) { par[i] = v; par_save(); }
        return OK_;
    }
    if (i >= R_TP1 && i <= R_TL3 && ctl.run != RUN_TEST) return E_LOCK;
    if (i >= R_ST1 && i <= R_SFL && ctl.run != RUN_SIM) return E_LOCK;
    switch (i) {
    case R_RUN:
        rt[R_TP1 - P_COUNT] = 0; rt[R_TP2 - P_COUNT] = 0; rt[R_TK41 - P_COUNT] = 0;
        rt[R_TLR - P_COUNT] = 0; rt[R_TL3 - P_COUNT] = 0;
        if (ctl.run != (uint8_t)v) ctl_reset();
        ctl.run = (uint8_t)v; break;
    case R_DAY:  day = (uint8_t)v; ctl.clock_ok = 1; rtc_set(); break;
    case R_TIME: minute = (uint16_t)v; second = 0; ctl.clock_ok = 1; rtc_set(); break;
    case R_CP1:  rt[i - P_COUNT] = v; return calibrate(1, v);
    case R_CP2:  rt[i - P_COUNT] = v; return calibrate(2, v);
    case R_DEF:  if (v) par_defaults(); break;
    default:     rt[i - P_COUNT] = v; break;
    }
    return OK_;
}

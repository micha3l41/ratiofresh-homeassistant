/* Regelung. Temperaturen in 0,1 Grad, Aufruf alle 100 ms */
#include "app.h"
ctl_t ctl;
uint8_t  day = 1;
uint16_t minute;
uint8_t  second;
int16_t  rt[V_COUNT - P_COUNT];

static int16_t  integ;              /* Integralanteil in 0,01 %, relativ */
static uint16_t idle_s10, tap_s10, follow_s, stby_t, hot_lock, cold_s10, test_s10, act_s;
static uint16_t run_on;              /* Nachlauf nach der Zapfung (0,1 s) */
static uint16_t off_t;               /* Pumpe 1 steht seit (0,1 s), hoechstens 30 min */
static uint8_t  stby_on, circ_on, dis_on, dis_armed;
static uint16_t dis_total;
static uint8_t  dis_add, dis_div;     /* Zuschlag auf T1, damit der Ruecklauf warm genug wird */

void activity(void) { act_s = 0; }
void clock_add(uint16_t s)
{
    while (s--) {
        if (act_s < 60000u) act_s++;
        if (follow_s) follow_s--;
        if (dis_on && T[2] != BAD_T && T[2] >= p10(P_DTEMP) && ctl.state == ST_DIS) ctl.dis_s++;
        if (dis_on) dis_total++;
        if (++second >= 60u) {
            second = 0;
            if (++minute >= 1440u) { minute = 0; if (++day > 7u) day = 1; }
            if (par[P_DMODE] == 1 && par[P_MODE] && ctl.clock_ok && minute == (uint16_t)par[P_DTIME]
                && (par[P_DDAY] == 0 || par[P_DDAY] == day)) dis_armed = 1;
        }
    }
}
void ctl_reset(void)
{   /* keine alten Messwerte oder Regelzustaende uebernehmen */
    uint8_t i;
    for (i = 1; i <= 4u; i++) T[i] = BAD_T;
    flow = 0; integ = 0; tap_s10 = 0; idle_s10 = 0; follow_s = 0; stby_on = 0; stby_t = 0;
    run_on = 0; circ_on = 0; dis_on = 0; dis_armed = 0; hot_lock = 0; cold_s10 = 0; test_s10 = 0;
}
void ctl_init(void)
{
    uint8_t i;
    for (i = 0; i < (uint8_t)(V_COUNT - P_COUNT); i++) rt[i] = vdesc[P_COUNT + i].df;
    off_t = 18000;
    ctl.state = ST_OFF; ctl.run = RUN_NORMAL; ctl.clock_ok = 0; ctl.dis_bad = 0; act_s = 0;
    ctl_reset();
}
/* Vorsteuerung: Adaptionswerte linear zwischen 10 %, 20 % .. 100 % Zapfmenge */
static int16_t feedforward(uint16_t f)
{
    int16_t x = muldiv((int16_t)f, 100, par[P_MAXL]);             /* 0,1 % */
    uint8_t n = P_A1; int16_t a;
    if (x > 1000) x = 1000;
    ctl.slot = 1;
    while (x > 100 && n < P_A10) { x -= 100; n++; ctl.slot++; }   /* x: Rest im Abschnitt */
    a = par[n];
    if (n == P_A1) return (int16_t)(a * 10);
    return (int16_t)((int16_t)(a - par[n - 1u]) * x / 10 + par[n - 1u] * 10);
}
/* liefert Pumpenleistung in % */
static uint8_t regulate(int16_t set, int16_t ff10)
{
    int16_t e = (int16_t)(set - T[1]), u, lo = par[P_P1MIN], rel;
    ctl.set = set;
    if (par[P_P1M] == 3) return 100;        /* Pumpe mit eigener Elektronik: nur schalten */
    if (e > 600) e = 600;
    if (T[4] != BAD_T && par[P_PRIMF]) {    /* heisser Vorlauf braucht weniger */
        int16_t c = (int16_t)(1000 + muldiv(par[P_PRIMF], (int16_t)(600 - T[4]), 100));
        if (c < 500) c = 500;
        if (c > 1500) c = 1500;
        ff10 = muldiv(ff10, c, 1000);
    }
    if (e < -50) { if (integ > 0) integ = 0; return 0; }          /* > 5 K zu heiss: aus */
    rel = (int16_t)(muldiv(e, 50, par[P_KPV]) + integ / 10);      /* 0,1 % */
    if (rel > 9000) rel = 9000;
    u = muldiv(ff10, (int16_t)(1000 + rel), 10000);
    /* Integral nur, wenn die Stellgroesse nicht am Anschlag ist */
    if (!((u >= 100 && e > 0) || (u <= lo && e < 0))) {
        int16_t d = e;                                            /* 1 K Fehler: 1 %/s */
        if (d > 300) d = 300;
        integ += d;
        if (integ > 6000) integ = 6000;
        if (integ < -6000) integ = -6000;
    }
    if (u < lo) u = lo;
    if (u > 100) u = 100;
    return (uint8_t)u;
}
static uint8_t in_slot(void)
{
    uint8_t i, b = (day >= 6u) ? P_E1A : P_W1A;
    if (!ctl.clock_ok) return 0;
    for (i = 0; i < 3u; i++) {
        uint16_t a = (uint16_t)par[b + 2u * i], z = (uint16_t)par[b + 2u * i + 1u];
        if (a < z && minute >= a && minute < z) return 1;
    }
    return 0;
}
static uint8_t circ_power(void)
{
    int16_t u = (int16_t)(par[P_P2MIN] + muldiv((int16_t)(T[1] - T[2] - p10(P_GAP)), 10, par[P_KPZ]));
    if (u < par[P_P2MIN]) u = par[P_P2MIN];
    if (u > 100) u = 100;
    return (uint8_t)u;
}
static void automatic(void)
{
    uint8_t tap = (uint8_t)(flow >= 10u);
    int16_t lim = p10(P_LIM);
    uint8_t want;

    ctl.p1 = 0; ctl.p2 = 0; ctl.k41 = 0; ctl.state = ST_IDLE; ctl.set = p10(P_WW);
    ctl.fault = F_NONE;
    if (T[1] == BAD_T) { ctl.fault = F_T1; integ = 0; return; }   /* ohne T1 nichts */
    if (T[2] == BAD_T) ctl.fault = F_T2;

    /* --- Desinfektion anfordern / beenden --- */
    if (par[P_DMODE] == 0) { dis_on = 0; dis_armed = 0; ctl.dis_bad = 0; }
    if (!dis_on && (dis_armed || par[P_DMODE] == 2) && T[2] != BAD_T) {
        dis_on = 1; dis_armed = 0; ctl.dis_s = 0; dis_total = 0; ctl.dis_bad = 0; dis_add = 30; dis_div = 0;
    }
    if (dis_on && par[P_DMODE] == 1) {
        if (ctl.dis_s >= (uint16_t)par[P_DDUR] * 60u) dis_on = 0;
        else if (dis_total > 10800u) { dis_on = 0; ctl.dis_bad = 1; }   /* nach 3 h aufgeben */
    }
    if (dis_on && T[2] == BAD_T) { dis_on = 0; ctl.dis_bad = 1; }
    if (dis_on) { lim = (int16_t)(p10(P_DTEMP) + 150); if (lim > 800) lim = 800; ctl.k41 = (uint8_t)(T[3] != BAD_T && T[3] < (par[P_DTEMP] + par[P_DRISE]) * 10); }

    /* --- Zapfung: immer mit normalem Sollwert, auch in der Desinfektion --- */
    if (tap) {
        if (tap_s10 == 0u) integ = 0;
        if (tap_s10 < 60000u) tap_s10++;
        ctl.state = ST_TAP; stby_on = 0;
        ctl.p1 = regulate(p10(P_WW), feedforward(flow));
        follow_s = (uint16_t)par[P_FOLLOW] * 60u;
        idle_s10 = 0;
        if (T[4] != BAD_T && T[4] < p10(P_WW)) { if (cold_s10 < 600u) cold_s10++; } else cold_s10 = 0;
        if (!dis_on) lim = p10(P_LIM);
    } else {
        ctl.slot = 0;
        if (tap_s10) { tap_s10 = 0; integ = 0; }
        if (idle_s10 < 60000u) idle_s10++;
        if (dis_on) {
            ctl.state = ST_DIS;
            ctl.p2 = 100;
            if (++dis_div >= 50u) {             /* alle 5 s 0,1 K nachfuehren, hoechstens +10 K */
                dis_div = 0;
                if (T[2] < p10(P_DTEMP) + 5 && dis_add < 100u) dis_add++;
                if (T[2] > p10(P_DTEMP) + 20 && dis_add > 20u) dis_add--;
            }
            ctl.p1 = regulate((int16_t)(p10(P_DTEMP) + dis_add), 400);
        } else {
            /* --- Zirkulation (10 s Ruhe nach Zapfende, T2 zeigt sonst Kaltwasser) --- */
            want = (uint8_t)(par[P_P2M] && T[2] != BAD_T && idle_s10 > 100u
                   && (par[P_CMODE] == 0 || in_slot() || follow_s));
            if (!want || T[2] > p10(P_RLMAX)) { if (circ_on) integ = 0; circ_on = 0; }
            else if (T[2] < p10(P_RLMAX) - 20 && (circ_on || par[P_P1M] != 3 || off_t >= 18000u)) { if (!circ_on) integ = 0; circ_on = 1; }
            if (circ_on) {
                ctl.state = ST_CIRC; stby_on = 0;
                ctl.p2 = circ_power();
                ctl.p1 = regulate(p10(P_ZVL), p10(P_A1));
            } else if (par[P_P1M] != 3 && T[4] != BAD_T && T[3] != BAD_T && T[3] >= (par[P_SBY] + 5) * 10 && T[1] < p10(P_WW)) {
                /* --- Standby: Vorlauf warm halten, hoechstens 60 s, dann 2 min Pause --- */
                if (stby_t) stby_t--;
                if (!stby_on && T[4] < (par[P_SBY] - 1) * 10 && stby_t == 0u) { stby_on = 1; stby_t = 600; }
                if (stby_on && (T[4] >= (par[P_SBY] + 2) * 10 || stby_t == 0u)) { stby_on = 0; stby_t = 1200; }
                if (stby_on) { ctl.state = ST_STBY; ctl.p1 = (uint8_t)par[P_P1MIN]; ctl.set = p10(P_SBY); }
            } else stby_on = 0;
        }
    }
    /* --- EIN/AUS: nach der Zapfung weiterlaufen; 3 K vor der Abschaltung beenden,
       damit die naechste Zapfung nicht in die Sperre laeuft --- */
    if (tap) run_on = (uint16_t)par[P_P1N] * 600u;
    else if (T[1] > lim - 30 || par[P_P1M] != 3) run_on = 0;
    else if (run_on) { run_on--; if (!ctl.p1) { ctl.p1 = 100; ctl.state = ST_STBY; } }
    /* --- Schutz --- */
    if (T[1] > lim) hot_lock = 1;
    /* EIN/AUS: Wilo erlaubt 20 Starts je Stunde und 100 am Tag */
    if (T[1] < lim - 50 && (par[P_P1M] != 3 || off_t >= 1800u)) hot_lock = 0;
    if (hot_lock) { ctl.p1 = 0; ctl.fault = F_HOT; integ = 0; }
    if (!par[P_P1M]) ctl.p1 = 0;
    if (!par[P_P2M]) ctl.p2 = 0;
    if (ctl.p1) off_t = 0; else if (off_t < 18000u) off_t++;
    if (ctl.fault == F_NONE && cold_s10 >= 600u) ctl.fault = F_COLD;
    if (ctl.fault == F_NONE && ctl.dis_bad) ctl.fault = F_DIS;
}
void ctl_task_100ms(void)
{
    uint8_t p1 = 0, p2 = 0, k = 0;
    /* Test endet nach 10 min, Simulation nach 60 min ohne Eingabe */
    if ((ctl.run == RUN_TEST && act_s > 600u) || (ctl.run == RUN_SIM && act_s > 3600u)) val_set(R_RUN, RUN_NORMAL);

    if (ctl.run == RUN_TEST) {
        ctl.state = ST_TEST; ctl.fault = F_NONE; dis_on = 0;
        /* Pumpe 1 im Test: hoechstens 30 s am Stueck, nicht ueber der Grenztemperatur */
        if (rt[R_TP1 - P_COUNT]) { if (++test_s10 > 300u) rt[R_TP1 - P_COUNT] = 0; } else test_s10 = 0;
        if (par[P_CALOK] && T[1] != BAD_T && T[1] > p10(P_LIM)) rt[R_TP1 - P_COUNT] = 0;
        ctl.p1 = p1 = (uint8_t)rt[R_TP1 - P_COUNT];
        ctl.p2 = p2 = (uint8_t)rt[R_TP2 - P_COUNT];
        ctl.k41 = k = (uint8_t)rt[R_TK41 - P_COUNT];
        ctl.led_r = (uint8_t)rt[R_TLR - P_COUNT]; ctl.led_3 = (uint8_t)rt[R_TL3 - P_COUNT];
    } else {
        test_s10 = 0;
        if (ctl.run == RUN_SIM) automatic();            /* rechnet nur, schaltet nichts */
        else if (par[P_MODE] && par[P_CALOK]) { automatic(); p1 = ctl.p1; p2 = ctl.p2; k = ctl.k41; }
        else {
            ctl.p1 = 0; ctl.p2 = 0; ctl.k41 = 0; ctl.state = ST_OFF; integ = 0; dis_on = 0; dis_armed = 0;
            ctl.fault = par[P_CALOK] ? F_NONE : F_NOCAL;
        }
        ctl.led_r = (uint8_t)(ctl.fault != F_NONE); ctl.led_3 = ctl.k41;
    }
    io_pumps(p1, p2, (uint16_t)par[P_PINT]);
    hal_k41(k); hal_led_red(ctl.led_r); hal_led3(ctl.led_3);
}

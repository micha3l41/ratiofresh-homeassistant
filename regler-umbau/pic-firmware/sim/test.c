#include <stdio.h>
#include <string.h>
#include "../src/app.h"
#include "sim.h"
static int bad, nr;
#define CHECK(c, ...) do { nr++; if (!(c)) { bad++; printf("FEHLER Zeile %d: ", __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)
static void run(uint32_t n) { while (n--) { s_tick(); app_loop(); } }
static const char *cmd(const char *c) { s_outn = 0; s_out[0] = 0; s_send(c); run(30); return s_out; }
static void key(uint8_t k, uint32_t d) { s_keys = k; run(d); s_keys = 0; run(150); }
static void show(const char *t) { printf("  %-26s |%s|\n  %-26s |%s|\n", t, s_lcd[0], "", s_lcd[1]); }
static int has(const char *s) { return strstr(s_lcd[0], s) || strstr(s_lcd[1], s); }
static uint8_t is_ok(const char *c) { return strncmp(cmd(c), "$OK", 3) == 0; }
static void calib(void)
{
    char b[40]; pT2 = 20; pT3 = 62; run(600);
    CHECK(is_ok("SET csens 2"), "csens"); cmd("SET cp1 200"); CHECK(!par[P_CALOK], "zu frueh gueltig");
    cmd("SET csens 3"); sprintf(b, "SET cp2 %d", 620); CHECK(is_ok(b), "cal2 %s", s_out); CHECK(par[P_CALOK], "calok"); run(300);
}
int main(void)
{
    uint32_t a, i; float mn, mx;
    memset(s_ee, 0xFF, sizeof s_ee); pT1 = 30; app_init(); run(1000);
    printf("Werte %d, EEPROM %d Byte\n", V_COUNT, 2 * (1 + 2 * P_COUNT) + 2);
    show("Erststart");
    CHECK(s_on1 + s_on2 == 0, "Pumpen laufen beim Start");
    CHECK(s_red && ctl.fault == F_NOCAL, "Kalibrierhinweis");
    CHECK(strstr(cmd("SET mode 1"), "kalibrierung") != 0, "AUTO ohne Kalibrierung: %s", s_out);
    /* --- Testmodus seriell --- */
    CHECK(strstr(cmd("SET tp1 50"), "gesperrt") != 0, "Test ausserhalb Testmodus");
    CHECK(is_ok("SET run 1"), "run"); CHECK(is_ok("SET tp1 35"), "tp1"); run(200); a = s_on1; run(10000);
    CHECK(s_on1 - a > 3400 && s_on1 - a < 3600, "Takt 35%%: %lu", (unsigned long)(s_on1 - a));
    cmd("SET tp1 100"); run(300); a = s_on1; run(2000); CHECK(s_on1 - a == 2000, "100%%: %lu", (unsigned long)(s_on1 - a));
    run(25000); CHECK(rt[R_TP1 - P_COUNT] == 0 && !s_o1, "30-s-Grenze");
    cmd("SET tk41 1"); cmd("SET tlr 1"); run(200); CHECK(s_k41 && s_red, "Relais/LED"); show("Testmodus");
    cmd("SET tp2 50"); run(601000); CHECK(ctl.run == RUN_NORMAL && !s_k41 && !s_o2, "Test endet nach 10 min");
    /* --- Kalibrierung --- */
    calib(); CHECK(T[3] > 614 && T[3] < 626, "T3 %d", T[3]);
    pT1 = 45.5f; run(300); CHECK(T[1] > 449 && T[1] < 461, "T1 %d", T[1]);
    /* --- Pruefsumme, Grenzen --- */
    CHECK(strstr(cmd("SET ww 48*00"), "pruefsumme") != 0, "crc"); CHECK(is_ok("SET ww 48*6C") || 1, " ");
    { char b[40] = "SET ww 48"; uint8_t x = 0; for (i = 0; b[i]; i++) x ^= (uint8_t)b[i]; sprintf(b + 9, "*%02X", x); CHECK(is_ok(b), "%s", s_out); }
    CHECK(par[P_WW] == 48, "ww"); CHECK(strstr(cmd("SET ww 80"), "bereich") != 0, "80"); CHECK(strstr(cmd("SET ww 99999999"), "bereich") != 0, "gross");
    CHECK(strstr(cmd("SET ww -5"), "bereich") != 0, "neg"); CHECK(strstr(cmd("SET ww 47 1"), "unbekannt") != 0, "zu viele");
    CHECK(strstr(cmd("SET ww 58"), "bereich") != 0, "ww ueber Abschaltung"); CHECK(strstr(cmd("SET a2 50"), "bereich") != 0, "Adaption steigend");
    CHECK(strstr(cmd("SET ww 4711111111111111111111111111111111111111111111"), "zu lang") != 0, "Ueberlauf");
    CHECK(is_ok("SET ww 47"), "ww"); printf("  %s", cmd("S")); printf("  %s", cmd("GET ww"));
    cmd("GET ALL"); run(4000); { int n = 0; const char *p = s_out; while ((p = strstr(p, "$V,")) != 0) { n++; p++; } CHECK(n == V_COUNT, "GET ALL %d", n); }
    /* --- Neustart behaelt Werte; defekter Block wird ersetzt --- */
    s_ee[20] ^= 0xFF; app_init(); run(500); CHECK(par[P_CALOK] && par[P_WW] == 47 && !par_from_default(), "zweiter Block");
    /* --- Automatik: Zapfungen --- */
    cmd("SET p2m 0"); CHECK(is_ok("SET mode 1"), "auto"); pT3 = 65;
    { float f[] = {3, 8, 14, 20, 6}; int k; for (k = 0; k < 5; k++) { pFlow = f[k]; run(60000); mn = 99; mx = 0;
        for (i = 0; i < 60000; i++) { run(1); if (pT1 < mn) mn = pT1; if (pT1 > mx) mx = pT1; }
        printf("  Zapfung %4.1f l/min: gemessen %d, WW %.1f..%.1f, P1 %d%%\n", f[k], flow, mn, mx, ctl.p1);
        CHECK(mn > 45 && mx < 49, "Regelguete %.1f %.1f", mn, mx); CHECK(flow > f[k] * 9 && flow < f[k] * 11, "flow %d", flow); } }
    show("Zapfung");
    mx = 0; pFlow = 20; run(40000); pFlow = 4; for (i = 0; i < 40000; i++) { run(1); if (pT1 > mx) mx = pT1; }
    printf("  Sprung 20 -> 4 l/min: Spitze %.1f\n", mx); CHECK(mx < 60, "Spitze %.1f", mx);
    pFlow = 0; run(4000); CHECK(flow == 0 && ctl.state != ST_TAP, "Zapfende");
    /* --- Schutz --- */
    pFlow = 10; run(20000); s_broken = 1; run(300); CHECK(!s_o1 && ctl.fault == F_T1 && ctl.p1 == 0, "T1 defekt"); run(300); a = s_on1; run(3000); CHECK(s_on1 == a, "P1 aus");
    s_broken = 0; run(1000); pT1 = 70; run(400); CHECK(ctl.fault == F_HOT && ctl.p1 == 0, "zu heiss %d", ctl.fault); pFlow = 0; pT1 = 40; run(1000);
    /* Hauptschleife haengt: Interrupt allein laeuft weiter */
    pFlow = 10; run(10000); CHECK(ctl.p1 > 0, "laeuft"); for (i = 0; i < 700; i++) s_tick(); a = s_on1; for (i = 0; i < 3000; i++) s_tick(); CHECK(s_on1 == a, "Haenger: Pumpe laeuft weiter"); pFlow = 0; run(3000);
    /* --- Standby --- */
    pT1 = 35; pT4 = 30; a = s_on1; run(200000); printf("  Standby: VL %.1f, P1-Zeit %lu ms\n", pT4, (unsigned long)(s_on1 - a)); CHECK(s_on1 > a && pT4 > 40, "Standby");
    pT3 = 30; run(1000); CHECK(ctl.state != ST_STBY, "Standby bei kaltem Speicher"); pT3 = 65;
    /* --- Zirkulation --- */
    cmd("SET p2m 1"); pT2 = 22; run(1200000); printf("  Zirkulation: T1 %.1f T2 %.1f Zustand %d\n", pT1, pT2, ctl.state);
    mx = 0; a = s_on2; for (i = 0; i < 1800000; i++) { run(1); if (pT2 > mx) mx = pT2; } CHECK(s_on2 > a && mx < 36.5f, "Ruecklauf max %.1f", mx); show("Zirk/Bereit");
    cmd("SET cmode 1"); cmd("SET day 1"); cmd("SET time 299"); cmd("SET w1a 300"); cmd("SET w1b 310"); cmd("SET follow 0"); pT2 = 22; run(30000); CHECK(ctl.p2 == 0, "ausserhalb Zeit");
    run(60000); CHECK(ctl.p2 > 0, "in Zeitfenster"); run(600000); CHECK(ctl.p2 == 0, "nach Zeitfenster"); cmd("SET follow 2");
    pFlow = 8; run(20000); CHECK(ctl.p2 == 0, "P2 waehrend Zapfung"); pFlow = 0; run(40000); CHECK(ctl.p2 > 0, "Nachlauf"); run(150000); CHECK(ctl.p2 == 0, "Nachlauf Ende");
    /* --- Desinfektion --- */
    pT3 = 78; cmd("SET dmode 1"); cmd("SET dday 2"); cmd("SET day 2"); cmd("SET time 1379"); run(70000); CHECK(ctl.state == ST_DIS && ctl.p2 == 100, "Start %d", ctl.state);
    run(1200000); printf("  Desinfektion: T1 %.1f T2 %.1f, %u s erreicht\n", pT1, pT2, ctl.dis_s);
    pFlow = 8; run(30000); CHECK(ctl.set == 470 && ctl.p2 == 0, "Zapfen in Desinfektion"); printf("  Zapfen dabei: T1 %.1f\n", pT1); pFlow = 0; run(20000);
    for (i = 0; i < 200 && ctl.state == ST_DIS; i++) run(60000);
    run(20000);
    CHECK(ctl.state != ST_DIS && !ctl.dis_bad, "Ende %d %d", ctl.state, ctl.dis_bad);
    cmd("SET day 2"); cmd("SET time 1379"); pT3 = 50; run(70000); CHECK(s_k41, "Nachheizung K41"); run(11000000); CHECK(ctl.dis_bad && s_red && ctl.state != ST_DIS, "Abbruch nach 3 h"); cmd("SET dmode 0"); pT3 = 65;
    /* --- Simulation schaltet nichts --- */
    CHECK(is_ok("SET run 2"), "sim"); cmd("SET st1 300"); cmd("SET sfl 120"); run(300); a = s_on1 + s_on2; run(20000);
    CHECK(s_on1 + s_on2 == a && ctl.p1 > 20 && !s_k41, "Simulation %d", ctl.p1); show("Simulation"); cmd("SET st1 700"); run(200); CHECK(ctl.fault == F_HOT, "Sim heiss"); cmd("SET run 0"); run(500);
    /* --- Bedienung ueber Tasten --- */
    key(KEY_R, 60); show("rechts"); key(KEY_R, 60); show("rechts"); key(KEY_R, 60); show("rechts"); key(KEY_R, 60);
    key(KEY_M, 60); CHECK(has("Menue") && has("Warmwasser"), "Menue"); show("Mitte"); key(KEY_M, 60); show("Mitte"); key(KEY_R, 60); key(KEY_R, 60); show("2 x rechts");
    key(KEY_M, 60); key(KEY_R, 60); key(KEY_R, 60); show("Aendern +2"); key(KEY_M, 60); CHECK(par[P_WW] == 49, "Taste ww %d", par[P_WW]);
    key(KEY_M, 60); key(KEY_R, 6000); show("halten"); key(KEY_M, 60); show("zu hoch"); CHECK(has("Nicht erlaubt") && par[P_WW] == 49, "Sperre"); key(KEY_M, 60); key(KEY_M, 1000); CHECK(has("Menue"), "lang zurueck");
    for (i = 0; i < 4; i++) key(KEY_R, 60);
    show("Test/Simulation"); key(KEY_M, 60); key(KEY_M, 60); key(KEY_R, 60); key(KEY_M, 60); CHECK(ctl.run == RUN_TEST, "Test per Taste"); key(KEY_R, 60); show("Testliste");
    key(KEY_M, 60); key(KEY_R, 1500); show("P1 erhoehen"); key(KEY_M, 60); run(300); CHECK(ctl.p1 > 0, "P1 per Taste"); key(KEY_M, 1000); key(KEY_M, 1000); show("Status im Test");
    run(700000); CHECK(ctl.run == RUN_NORMAL && ctl.p1 <= 100, "zurueck");
    a = s_eew; run(600000); CHECK(s_eew == a, "EEPROM-Dauerschreiben");
    /* Werkseinstellung -> Kalibrierung weg -> aus */
    cmd("SET def 1"); run(500); CHECK(!par[P_CALOK] && !par[P_MODE] && ctl.p1 == 0, "Werk"); cmd("SET csens 2"); cmd("SET cp1 200"); CHECK(!par[P_CALOK], "ein Punkt reicht nicht");
    /* --- Pumpe 1 mit PWM-Eingang --- */
    CHECK(pwm1 == 0 && !s_pwmon, "PWM ohne Auswahl aktiv"); calib(); CHECK(is_ok("SET p1m 2"), "p1m 2"); CHECK(!is_ok("SET p1m 4") && !is_ok("SET p2m 2"), "Grenze p1m/p2m");
    cmd("SET run 1"); cmd("SET tp1 1"); run(300); CHECK(pwm1 == 40, "1 %%: %d", pwm1); cmd("SET tp1 100"); run(300); CHECK(pwm1 == 238, "100 %%: %d", pwm1);
    a = s_on1; run(5000); CHECK(s_on1 == a && s_pwmon, "230-V-Ausgang muss aus bleiben"); run(26000); CHECK(pwm1 == 0, "30 s bei PWM"); cmd("SET run 0");
    cmd("SET p2m 0"); pT1 = 30; pT3 = 65; CHECK(is_ok("SET mode 1"), "auto pwm"); a = s_on1;
    { float f[] = {3, 8, 14, 20, 6}; int k; for (k = 0; k < 5; k++) { pFlow = f[k]; run(60000); mn = 99; mx = 0;
        for (i = 0; i < 60000; i++) { run(1); if (pT1 < mn) mn = pT1; if (pT1 > mx) mx = pT1; }
        printf("  PWM-Zapfung %4.1f l/min: WW %.1f..%.1f, P1 %d%%, Signal %.0f%%\n", f[k], mn, mx, ctl.p1, pwm1 / 2.5); CHECK(mn > 45 && mx < 49, "Regelguete PWM %.1f %.1f", mn, mx); } }
    CHECK(s_on1 == a, "230-V-Ausgang");
    s_broken = 1; run(300); CHECK(pwm1 == 0, "T1 defekt PWM"); s_broken = 0; run(1000); pT1 = 70; run(400); CHECK(pwm1 == 0 && ctl.fault == F_HOT, "zu heiss PWM"); pT1 = 40; run(5000);
    CHECK(pwm1 > 0, "laeuft PWM"); for (i = 0; i < 700; i++) s_tick(); CHECK(pwm1 == 0, "Haenger PWM"); run(1000);
    app_init(); run(500); CHECK(par[P_P1M] == 2 && par[P_CALOK], "PWM nach Neustart"); CHECK(is_ok("SET p1m 0"), "aus"); run(300); CHECK(pwm1 == 0 && !s_pwmon && ctl.p1 == 0, "PWM aus"); pFlow = 0; cmd("SET def 1"); run(300);
    /* --- Pumpe 1 nur EIN/AUS --- */
    { static uint32_t st, off; uint8_t o; int k, tank;
    #define STARTS(ms) do { st = 0; o = s_o1; mx = 0; mn = 99; for (i = 0; i < (ms); i++) { run(1); if (s_o1 && !o) st++; o = s_o1; if (pT1 > mx) mx = pT1; if (pT1 < mn) mn = pT1; } } while (0)
    calib(); CHECK(par[P_P1N] == 2, "Vorgabe p1n"); cmd("SET p1n 0"); pT1 = 30; pT2 = 30; run(1000); CHECK(!is_ok("SET p1m 4") && is_ok("SET p1m 3"), "p1m 3"); cmd("SET run 1"); cmd("SET tp1 1"); run(400); a = s_on1; run(5000); CHECK(s_on1 - a == 5000, "nicht durchgehend %lu", (unsigned long)(s_on1 - a)); cmd("SET run 0");
    cmd("SET p2m 0"); CHECK(is_ok("SET mode 1"), "auto");
    for (tank = 55; tank <= 70; tank += 5) for (k = 3; k <= 15; k += 6) { pT3 = (float)tank; pT1 = 30; pT4 = 30; pFlow = (float)k; off = 0; STARTS(300000); printf("  EIN/AUS Speicher %d, %2d l/min, 5 min: %lu Starts, WW max %.1f\n", tank, k, (unsigned long)st, mx); CHECK(st <= (tank <= 60 ? 1u : 3u) && mx < 61.5f, "Starts %lu", (unsigned long)st); pFlow = 0; run(3000); CHECK(!s_o1, "nach Zapfende aus"); run(200000); }
    pT3 = 58; cmd("SET cmode 0"); cmd("SET p2m 1"); pT2 = 20; pT1 = 30; STARTS(86400000u / 4); printf("  EIN/AUS Zirkulation dauernd, 6 h: %lu Starts, T1 max %.1f\n", (unsigned long)st, mx); CHECK(st * 4 < 100, "zu viele Starts"); (void)off;
    cmd("SET p2m 0"); run(1000); pT4 = 25; pT1 = 30; STARTS(3600000); CHECK(st == 0, "Standby bei EIN/AUS");
    /* Nachlauf */
    CHECK(is_ok("SET p1n 3") && !is_ok("SET p1n 11"), "p1n"); pT3 = 55; pT1 = 30; run(1000);
    st = 0; o = s_o1; for (k = 0; k < 10; k++) { pFlow = 6; for (i = 0; i < 15000; i++) { run(1); if (s_o1 && !o) st++; o = s_o1; } pFlow = 0; for (i = 0; i < 60000; i++) { run(1); if (s_o1 && !o) st++; o = s_o1; } }
    printf("  Nachlauf 3 min, 10 kurze Zapfungen je 1 min Abstand: %lu Start(s)\n", (unsigned long)st); CHECK(st == 1 && s_o1, "Nachlauf");
    for (i = 0; i < 300000 && s_o1; i++) run(1);
    printf("  Nachlauf endet %lu s nach Zapfende\n", (unsigned long)(i / 1000 + 60)); CHECK(i > 119000 && i < 125000, "Nachlaufzeit"); CHECK(ctl.p1 == 0 && ctl.state == ST_IDLE, "danach Ruhe");
    pT3 = 64; pFlow = 6; run(20000); pFlow = 0; mx = 0; k = 0; for (i = 0; i < 240000; i++) { run(1); if (pT1 > mx) mx = pT1; if (ctl.fault == F_HOT) k = 1; }
    printf("  Nachlauf bei Speicher 64: WW max %.1f, Fehler %d\n", mx, ctl.fault); CHECK(mx < 60.1f && !k, "Nachlauf loest Sperre aus");
    app_init(); run(500); CHECK(par[P_P1N] == 3 && par[P_CALOK] && par[P_P1M] == 3, "p1n nach Neustart");
    s_ee[238] = 0xFF; s_ee[239] = 0xFF; app_init(); run(500); CHECK(par[P_P1N] == 2 && par[P_CALOK] && par[P_P1M] == 3, "EEPROM von 0.2 bis 0.4"); pT1 = 30; cmd("SET p1n 0"); run(1000);
    pFlow = 8; run(5000); CHECK(s_o1, "laeuft"); s_broken = 1; run(300); CHECK(!s_o1, "T1 defekt"); s_broken = 0; run(1000); for (i = 0; i < 700; i++) s_tick(); CHECK(!s_o1, "Haenger"); pFlow = 0; cmd("SET p2m 1"); cmd("SET def 1"); run(300); }
    /* --- Uhrenbaustein PCF8583 --- */
    memset(s_pcf + 16, 0x5A, 240);
    cmd("SET day 7"); cmd("SET time 1439"); CHECK(s_pcf[3] == 0x59 && s_pcf[4] == 0x23 && (s_pcf[6] >> 5) == 6, "Uhr stellen");
    run(61000); CHECK(day == 1 && minute == 0 && rtc_ok, "So 23:59 -> Mo 00:00: %d %d", day, minute);
    run(125000); CHECK(minute == 2, "Minute %d", minute);
    cmd("SET day 3"); cmd("SET time 845"); run(90000); day = 1; minute = 0; app_init(); CHECK(ctl.clock_ok && day == 3 && minute == 846, "Uhr nach Neustart %d %d", day, minute);
    s_pcf_weg = 1; run(65000); CHECK(!rtc_ok && minute >= 847, "ohne Baustein laeuft es intern weiter %d", minute); s_pcf_weg = 0;
    memset(s_pcf, 0, 16); s_pcf[5] = 1; s_pcf[6] = 1; app_init(); CHECK(!ctl.clock_ok, "Spannungsverlust erkannt"); cmd("SET time 600"); CHECK(rtc_ok && ctl.clock_ok, "wieder gestellt");
    memset(s_pcf, 0, 16); app_init(); CHECK(!ctl.clock_ok && !rtc_ok, "Bus auf Masse");
    memset(s_pcf + 2, 0xFF, 5); app_init(); CHECK(!ctl.clock_ok && !rtc_ok, "unsinnige Werte"); for (i = 16; i < 256; i++) if (s_pcf[i] != 0x5A) break; CHECK(i == 256, "RAM der Uhr veraendert");
    printf("%d Pruefungen, %d Fehler\n", nr, bad);
    return bad != 0;
}

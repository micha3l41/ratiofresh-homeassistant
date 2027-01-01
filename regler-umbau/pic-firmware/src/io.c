/* Fuehler, Durchfluss, Pumpentakt */
#include "app.h"
int16_t  T[5];
uint16_t rawv[5];
uint16_t flow;
uint16_t ecount[2];

/* ---- Interruptteil ---- */
static volatile uint16_t pm_req[2];          /* ms Einschaltzeit je Intervall, Anteil genau */
static uint16_t pm_acc[2], pm_on[2];
static uint16_t pm_cnt;
static volatile uint16_t p_int = 200;
volatile uint8_t pwm1;
static volatile uint8_t  alive;             /* Hauptschleife lebt (x 10 ms) */
static volatile uint16_t e_age[2], e_per[2], e_cnt[2];
static volatile uint8_t  e_db[2], e_st[2];

static void pump_plan(uint8_t i)
{   /* Wellenpakete in ganzen Netzperioden (20 ms), Rest wird mitgenommen */
    uint16_t a = pm_acc[i], o = 0, q = pm_req[i];
    if (q == 0u) a = 0;
    else {
        a += q;
        while (a >= 20u && o < p_int) { a -= 20u; o += 20u; }
    }
    pm_acc[i] = a; pm_on[i] = o;
}
uint8_t io_tick_1ms(uint8_t e)
{
    static uint8_t d10;
    uint8_t i, r = 0;
    for (i = 0; i < 2u; i++) {
        uint8_t b = (uint8_t)((e >> i) & 1u);
        if (e_age[i] < 60000u) e_age[i]++;
        if (b != e_st[i]) {
            if (++e_db[i] >= 5u) {          /* 5 ms entprellt */
                e_st[i] = b; e_db[i] = 0;
                if (!b) { e_per[i] = e_age[i]; e_age[i] = 0; e_cnt[i]++; }
            }
        } else e_db[i] = 0;
    }
    if (++d10 >= 10u) { d10 = 0; if (alive) alive--; else pwm1 = 0; }
    if (pm_cnt == 0u) { pump_plan(0); pump_plan(1); }
    if (pm_req[0] && pm_cnt < pm_on[0]) r |= 1u;        /* Aus wirkt sofort */
    if (pm_req[1] && pm_cnt < pm_on[1]) r |= 2u;
    if (++pm_cnt >= p_int) pm_cnt = 0;
    return alive ? r : 0u;                  /* haengt das Programm: Pumpen aus */
}
/* ---- Hauptteil ---- */
void io_alive(void) { alive = 50; }
void io_pumps(uint8_t p1, uint8_t p2, uint16_t interval)
{
    uint16_t a, b;
    uint8_t w = (uint8_t)(par[P_P1M] == 2), d = 0;
    /* Profil "Solar": unter 5 % steht die Pumpe, bis 15 % = kleinste, ab 95 % = volle Drehzahl.
       Leistung 10..100 % wird zu 16..95 % Signal, unter 10 % wird 10 % genommen.
       Der 230-V-Ausgang Pumpe 1 bleibt dabei aus. */
    if (w) { if (p1) { if (p1 < 10u) p1 = 10; d = (uint8_t)(18u + 2u * p1 + p1 / 5u); } p1 = 0; }
    if (p1 && par[P_P1M] == 3) p1 = 100;    /* nie takten */
    pwm1 = d; hal_pwm(w);
    interval = (uint16_t)((interval / 20u) * 20u);
    a = (uint16_t)muldiv((int16_t)interval, p1, 100);
    b = (uint16_t)muldiv((int16_t)interval, p2, 100);
    hal_irq_off();
    p_int = interval; pm_req[0] = a; pm_req[1] = b;
    hal_irq_on();
}
int16_t raw_to_t(uint16_t raw, uint8_t ch)
{
    int16_t t;
    int16_t dr = (int16_t)(par[P_CR2] - par[P_CR1]);
    if (raw < 64u || raw > 8120u || dr == 0) return BAD_T;
    t = (int16_t)(muldiv((int16_t)((int16_t)raw - par[P_CR1]), (int16_t)(par[P_CT2] - par[P_CT1]), dr) + par[P_CT1]);
    t += par[P_OF1 + ch - 1u];
    if (t < -200 || t > 1250) return BAD_T;
    return t;
}
static uint8_t ch, wait_;
static uint16_t t_next;
static uint8_t first;
void io_init(void)
{
    uint8_t i;
    for (i = 0; i < 5u; i++) { T[i] = BAD_T; rawv[i] = 0; }
    for (i = 0; i < 2u; i++) {
        pm_req[i] = 0; pm_acc[i] = 0; pm_on[i] = 0;
        e_age[i] = 60000u; e_per[i] = 60000u; e_st[i] = 1; e_db[i] = 0; e_cnt[i] = 0;
    }
    pm_cnt = 0; ch = 1; first = 1; wait_ = 1; hal_mux(1); t_next = (uint16_t)(hal_ms() + 10u);
}
void io_task(void)
{
    uint16_t now = hal_ms();
    if ((int16_t)(now - t_next) < 0) return;
    t_next = (uint16_t)(now + 10u);
    {   /* je 10 ms ein Fuehler, gleitend gemittelt */
        uint16_t r = hal_adc8();
        if (first || r < 64u || r > 8120u) rawv[ch] = r;
        else {
            int16_t d = (int16_t)((int16_t)r - (int16_t)rawv[ch]);
            if (d > 400 || d < -400) rawv[ch] = r;
            else rawv[ch] = (uint16_t)((int16_t)rawv[ch] + (int16_t)((d + (d > 0 ? 2 : -2)) / 4));
        }
        if (ctl.run != RUN_SIM) T[ch] = raw_to_t(rawv[ch], ch);
        if (++ch > 4u) { ch = 1; first = 0; }
        hal_mux(ch);
    }
    {   /* Durchfluss aus dem Impulsabstand */
        uint8_t s = (uint8_t)(par[P_FIN] - 1);
        uint16_t per, age, lim;
        uint16_t f;
        hal_irq_off();
        per = e_per[s]; age = e_age[s]; ecount[0] = e_cnt[0]; ecount[1] = e_cnt[1];
        hal_irq_on();
        if (ctl.run == RUN_SIM) {
            uint8_t i;
            flow = (uint16_t)rt[R_SFL - P_COUNT];
            for (i = 1; i <= 4u; i++) T[i] = rt[R_ST1 - P_COUNT + i - 1u];
            return;
        }
        if (age > per) per = age;           /* Zapfung endet: Wert faellt */
        lim = (uint16_t)(60000u / (uint16_t)par[P_IMP]);    /* entspricht 1 l/min */
        if (per > lim || per == 0u) f = 0;
        else f = umuldiv(600u, 1000u, (uint16_t)((uint16_t)par[P_IMP] * per));
        if (f > 999u) f = 999u;
        flow = f;
    }
}

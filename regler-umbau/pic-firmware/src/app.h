#ifndef APP_H
#define APP_H
#include <stdint.h>
#include "hal.h"
#define FW_VERSION "0.5"
#define BAD_T ((int16_t)-9999)

/* ---- Werte: 0..P_COUNT-1 im EEPROM, danach nur im RAM ---- */
enum {
    /* Warmwasser */
    P_MODE, P_P1M, P_WW, P_ZVL, P_SBY, P_P1MIN, P_MAXL, P_P1N,
    /* Zirkulation */
    P_P2M, P_CMODE, P_RLMAX, P_GAP, P_FOLLOW, P_P2MIN,
    P_W1A, P_W1B, P_W2A, P_W2B, P_W3A, P_W3B,
    P_E1A, P_E1B, P_E2A, P_E2B, P_E3A, P_E3B,
    /* Desinfektion */
    P_DMODE, P_DDAY, P_DTIME, P_DTEMP, P_DDUR, P_DRISE,
    /* Service */
    P_LIM, P_PRIMF, P_KPZ, P_KPV, P_IMP, P_FIN, P_PINT, P_RSINT,
    P_OF1, P_OF2, P_OF3, P_OF4,
    /* Adaption */
    P_A1, P_A2, P_A3, P_A4, P_A5, P_A6, P_A7, P_A8, P_A9, P_A10,
    /* Kalibrierung (nur ueber Kalibrierfunktion) */
    P_CR1, P_CT1, P_CR2, P_CT2, P_CALOK,
    P_COUNT,
    /* --- RAM --- */
    R_RUN = P_COUNT,
    R_TP1, R_TP2, R_TK41, R_TLR, R_TL3,
    R_RAW1, R_RAW2, R_RAW3, R_RAW4, R_E1, R_E2,
    R_ST1, R_ST2, R_ST3, R_ST4, R_SFL,
    R_DAY, R_TIME,
    R_CSENS, R_CP1, R_CP2,
    R_DEF,
    V_COUNT
};
enum { K_INT, K_C, K_PC, K_K, K_MIN, K_CLK, K_L, K_MS, K_S, K_C10, K_L10,
       K_OFFAUTO, K_DZ, K_DAY, K_DMODE, K_YES, K_RUN, K_ONOFF, K_RO };
enum { RUN_NORMAL, RUN_TEST, RUN_SIM };
typedef struct { char key[7]; const char *label; int16_t mn, mx, df; uint8_t kind; } vdesc_t;
extern const vdesc_t vdesc[V_COUNT];
extern int16_t par[P_COUNT];

enum { OK_ = 0, E_KEY, E_RANGE, E_LOCK, E_CAL };
int16_t val_get(uint8_t i);
uint8_t val_set(uint8_t i, int16_t v);
void    par_load(void);
void    par_defaults(void);
uint8_t par_from_default(void);

/* ---- io.c ---- */
extern int16_t  T[5];             /* T[1]..T[4] in 0,1 Grad, BAD_T = Fehler */
extern uint16_t rawv[5];
extern uint16_t flow;             /* 0,1 l/min */
extern uint16_t ecount[2];
void io_init(void);
void io_task(void);               /* in der Hauptschleife */
void io_pumps(uint8_t p1, uint8_t p2, uint16_t interval);
void io_alive(void);
int16_t raw_to_t(uint16_t raw, uint8_t ch);

/* ---- control.c ---- */
enum { F_NONE, F_NOCAL, F_T1, F_T2, F_HOT, F_COLD, F_DIS };
enum { ST_OFF, ST_IDLE, ST_TAP, ST_STBY, ST_CIRC, ST_DIS, ST_TEST };
typedef struct {
    uint8_t p1, p2, k41, state, fault, run, slot, clock_ok, dis_bad, led_r, led_3;
    int16_t set;
    uint16_t dis_s;
} ctl_t;
extern ctl_t ctl;
extern uint8_t  day;              /* 1 = Mo .. 7 = So */
extern uint16_t minute;
extern uint8_t  second;
extern int16_t  rt[V_COUNT - P_COUNT];
void ctl_init(void);
void ctl_reset(void);             /* beim Wechsel Normal/Test/Simulation */
void ctl_task_100ms(void);
void clock_add(uint16_t s);
/* ---- rtc.c ---- */
extern uint8_t rtc_ok;
void rtc_init(void);
void rtc_set(void);
void rtc_task_100ms(void);
void activity(void);              /* Eingabe: setzt Test-Zeitablauf zurueck */

uint16_t umuldiv(uint16_t a, uint16_t b, uint16_t c);
int16_t muldiv(int16_t a, int16_t b, int16_t c);      /* a*b/c mit 32 Bit */
int16_t p10(uint8_t i);                               /* par[i] * 10       */

/* ---- text.c ---- */
uint8_t fmt_val(char *b, uint8_t kind, int16_t v);   /* mit Einheit */
uint8_t fmt_int(char *b, int16_t v);
uint8_t fmt_t10(char *b, int16_t v);
extern const char * const fault_txt[7];
extern const char * const state_txt[7];
/* ---- ui.c / serial.c ---- */
void ui_init(void);
void ui_task_10ms(void);
void ser_task(void);
void ser_second(void);
#endif

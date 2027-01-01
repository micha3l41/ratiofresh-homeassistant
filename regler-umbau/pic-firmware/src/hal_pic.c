/* PIC18F4520 auf novatec MDSL0729 V2.0  -  Compiler: XC8 v2.x oder SDCC
 * Takt: Resonator 8 MHz an Pin 13/14 x 4 (PLL) = 32 MHz. Faellt er aus, startet
 * das Programm nicht, und alle Ausgaenge bleiben hochohmig (Pumpen aus).
 * Der Uhrenquarz an Pin 15/16 wird nicht gebraucht, die Uhr ist der PCF8583. */
#include "hal.h"
#ifdef __SDCC
#include <pic18fregs.h>
#pragma stack 0x400 255
#pragma config OSC = HSPLL, FCMEN = OFF, IESO = OFF
#pragma config PWRT = ON, BOREN = SBORDIS, BORV = 1
#pragma config WDT = ON, WDTPS = 256
#pragma config MCLRE = ON, LPT1OSC = OFF, PBADEN = OFF, CCP2MX = PORTC
#pragma config STVREN = ON, LVP = OFF, XINST = OFF
#define CLRWDT() __asm__("clrwdt")
#define ISR_HEAD void isr(void) __interrupt(1)
/* 8 Befehle je us; Schleife braucht mindestens 8 Takte je Durchlauf */
static void wait_us(uint8_t n) { while (n--) { __asm__("nop\nnop\nnop"); } }
static void wait_ms(uint8_t n) { uint8_t i; while (n--) for (i = 0; i < 5u; i++) wait_us(200); }
#define __delay_us(n) wait_us(n)
#define __delay_ms(n) wait_ms(n)
#else
#include <xc.h>
#pragma config OSC = HSPLL, FCMEN = OFF, IESO = OFF
#pragma config PWRT = ON, BOREN = SBORDIS, BORV = 1
#pragma config WDT = ON, WDTPS = 256
#pragma config MCLRE = ON, LPT1OSC = OFF, PBADEN = OFF, CCP2MX = PORTC
#pragma config STVREN = ON, LVP = OFF, XINST = OFF
#define _XTAL_FREQ 32000000UL
#define ISR_HEAD void __interrupt(high_priority) isr(void)
#endif

/*  Pin  Port  Funktion            Pin   Port     Funktion
 *   2   RA0   Fuehler (analog)     25/26 RC6/RC7  seriell T / R
 *   4   RA2   rote LED             27    RD4      Pumpe 1 Warmwasser
 *   7   RA5   Relais K41           28-30 RD5-RD7  Tasten S61 S62 S63
 *  8-10 RE0-2 CD4051 C B A         34-37 RB1-RB4  LCD D4-D7
 *  15/16 RC0/1 Quarz, unbenutzt    38    RB5      LCD E
 *  19   RD0   Pumpe 2 Zirkulation  39    RB6      LCD R/W (immer 0)
 *  17   RC2   PWM Pumpe 1 (nur bei p1m = PWM)
 *  20   RD1   gruene LED 3         40    RB7      LCD RS
 *  21/22 RD2/3 Klemmen E1 E2       23/24 RC4/5    I2C SCL / SDA (PCF8583) */

static volatile uint16_t ms;
#define RXN 64u
#define TXN 64u
static volatile uint8_t rxb[RXN], txb[TXN];
static volatile uint8_t rxh, rxt, txh, txt_;

ISR_HEAD
{
    if (PIR1bits.TMR2IF) {
        uint8_t p;
        PIR1bits.TMR2IF = 0;
        ms++;
        p = io_tick_1ms((uint8_t)((PORTD >> 2) & 3u));
        if (p & 1u) LATDbits.LATD4 = 1; else LATDbits.LATD4 = 0;
        if (p & 2u) LATDbits.LATD0 = 1; else LATDbits.LATD0 = 0;
        CCPR1L = pwm1;
    }
    if (PIR1bits.RCIF) {
        uint8_t n = (uint8_t)((rxh + 1u) & (RXN - 1u));
        uint8_t bad = RCSTAbits.FERR;
        uint8_t c = RCREG;
        if (!bad && n != rxt) { rxb[rxh] = c; rxh = n; }
        if (RCSTAbits.OERR) { RCSTAbits.CREN = 0; RCSTAbits.CREN = 1; }
    }
    if (PIE1bits.TXIE && PIR1bits.TXIF) {
        if (txh != txt_) { TXREG = txb[txt_]; txt_ = (uint8_t)((txt_ + 1u) & (TXN - 1u)); }
        else PIE1bits.TXIE = 0;
    }
}

static uint8_t i_bit(uint8_t b);
static void i_stop(void);
void hal_init(void)
{
    /* zuerst alle Ausgaenge auf 0, erst danach Richtung setzen */
    LATA = 0; LATB = 0; LATC = 0; LATD = 0; LATE = 0;
    ADCON1 = 0x0E;              /* nur AN0 analog, Referenz = 5 V */
    CMCON  = 0x07;
    TRISA = 0xDB; TRISB = 0x01; TRISC = 0xFF; TRISD = 0xEC; TRISE = 0x00;
    ADCON2 = 0xA6;              /* rechtsbuendig, 8 TAD, Fosc/64 */
    ADCON0 = 0x01;
    SPBRGH = (uint8_t)(416u >> 8); SPBRG = (uint8_t)(416u & 0xFFu); /* 19200 */
    BAUDCON = 0x08; TXSTA = 0x24; RCSTA = 0x90;
    PR2 = 249; T2CON = 0x0E;    /* 32 MHz/4 /16 /250 /2 = 1 kHz */
    CCPR1L = 0; CCP1CON = 0x0C;  /* PWM mit demselben Zaehler: 2 kHz */
    { uint8_t i; for (i = 0; i < 9u; i++) i_bit(1); i_stop(); }   /* I2C freitakten */
    RCONbits.IPEN = 0;
    PIR1 = 0; PIE1bits.TMR2IE = 1; PIE1bits.RCIE = 1;
    INTCONbits.PEIE = 1; INTCONbits.GIE = 1;
}
void hal_wdt(void)     { CLRWDT(); }
void hal_irq_off(void) { INTCONbits.GIE = 0; }
void hal_irq_on(void)  { INTCONbits.GIE = 1; }
uint16_t hal_ms(void)
{
    uint16_t v;
    hal_irq_off(); v = ms; hal_irq_on();
    return v;
}
/* ---- I2C von Hand: Leitungen nur nach 0 ziehen, 1 macht der Pull-up ---- */
#define SCL_1() (TRISCbits.TRISC4 = 1)
#define SCL_0() (TRISCbits.TRISC4 = 0)
#define SDA_1() (TRISCbits.TRISC5 = 1)
#define SDA_0() (TRISCbits.TRISC5 = 0)
static void i_w(void) { __delay_us(5); }
static uint8_t i_bit(uint8_t b)
{
    uint8_t v = 0;
    if (b) SDA_1(); else SDA_0();
    i_w(); SCL_1(); i_w();
    if (PORTCbits.RC5) v = 1;
    SCL_0();
    return v;
}
static uint8_t i_byte(uint8_t d, uint8_t ack)
{   /* sendet d und liest zugleich; Bit 9 = ack. Rueckgabe: gelesenes Byte */
    uint8_t i, v = 0;
    for (i = 0; i < 8u; i++) { v = (uint8_t)((v << 1) | i_bit((uint8_t)(d & 0x80u))); d = (uint8_t)(d << 1); }
    i = i_bit(ack);
    return ack == 2u ? i : v;           /* ack = 2: Quittung des Bausteins */
}
static void i_start(void) { SDA_1(); i_w(); SCL_1(); i_w(); SDA_0(); i_w(); SCL_0(); }
static void i_stop(void)  { SDA_0(); i_w(); SCL_1(); i_w(); SDA_1(); i_w(); }
uint8_t hal_pcf(uint8_t reg, uint8_t *b, uint8_t n, uint8_t rd)
{
    uint8_t e;
    i_start();
    e = i_byte(0xA2, 2);                /* nur A2h, das EEPROM liegt auf A0h */
    if (!e) e = i_byte(reg, 2);
    if (!e && rd) { i_start(); e = i_byte(0xA3, 2); }
    while (!e && n) {
        n--;
        if (rd) *b = i_byte(0xFF, (uint8_t)(n == 0u));
        else e = i_byte(*b, 2);
        b++;
    }
    i_stop();
    return (uint8_t)(e == 0u);
}
void hal_mux(uint8_t t)
{   /* T1..T4 = Adresse 1..4, T5 = 0, T6 = 7, T7 = 6, T8 = 5 (Leiterbahnen) */
    static const uint8_t m[9] = {0, 1, 2, 3, 4, 0, 7, 6, 5};
    LATE = m[t];
}
uint16_t hal_adc8(void)
{
    uint16_t s = 0; uint8_t i;
    for (i = 0; i < 8u; i++) {
        ADCON0bits.GO = 1;
        while (ADCON0bits.GO) { }
        s += (uint16_t)(((uint16_t)ADRESH << 8) | ADRESL);
    }
    return s;
}
uint8_t hal_keys(void)      { return (uint8_t)((uint8_t)(~PORTD) >> 5); }
uint8_t hal_e(void)         { return (uint8_t)((PORTD >> 2) & 3u); }
void hal_pwm(uint8_t on)    { if (on) TRISCbits.TRISC2 = 0; else TRISCbits.TRISC2 = 1; }
void hal_k41(uint8_t on)    { if (on) LATAbits.LATA5 = 1; else LATAbits.LATA5 = 0; }
void hal_led_red(uint8_t on){ if (on) LATAbits.LATA2 = 1; else LATAbits.LATA2 = 0; }
void hal_led3(uint8_t on)   { if (on) LATDbits.LATD1 = 1; else LATDbits.LATD1 = 0; }

static void lcd_nib(uint8_t n)
{
    LATB = (uint8_t)((LATB & 0xE1u) | (uint8_t)((n & 0x0Fu) << 1));
    __delay_us(1); LATBbits.LATB5 = 1; __delay_us(2); LATBbits.LATB5 = 0; __delay_us(1);
}
static void lcd_byte(uint8_t rs, uint8_t b)
{
    if (rs) LATBbits.LATB7 = 1; else LATBbits.LATB7 = 0;
    lcd_nib((uint8_t)(b >> 4)); lcd_nib(b);
    __delay_us(60);
}
void hal_lcd_init(void)
{
    uint8_t i;
    for (i = 0; i < 6u; i++) { __delay_ms(10); CLRWDT(); }
    LATBbits.LATB7 = 0; LATBbits.LATB6 = 0;
    lcd_nib(3); __delay_ms(5); lcd_nib(3); __delay_us(200); lcd_nib(3); __delay_us(200);
    lcd_nib(2); __delay_us(200);
    lcd_byte(0, 0x28); lcd_byte(0, 0x0C); lcd_byte(0, 0x06); lcd_byte(0, 0x01);
    __delay_ms(3);
}
void hal_lcd_goto(uint8_t row, uint8_t col) { lcd_byte(0, (uint8_t)((row ? 0xC0u : 0x80u) + col)); }
void hal_lcd_data(uint8_t c) { lcd_byte(1, c); }

int16_t hal_rx(void)
{
    uint8_t c;
    if (rxh == rxt) return -1;
    c = rxb[rxt]; rxt = (uint8_t)((rxt + 1u) & (RXN - 1u));
    return (int16_t)c;
}
void hal_tx(uint8_t c)
{
    uint8_t n = (uint8_t)((txh + 1u) & (TXN - 1u));
    while (n == txt_) { }               /* wartet hoechstens 0,6 ms je Zeichen */
    txb[txh] = c; txh = n;
    PIE1bits.TXIE = 1;
}
uint8_t hal_ee_read(uint8_t a)
{
    EEADR = a; EECON1bits.EEPGD = 0; EECON1bits.CFGS = 0; EECON1bits.RD = 1;
    return EEDATA;
}
void hal_ee_write(uint8_t a, uint8_t v)
{
    if (hal_ee_read(a) == v) return;
    EEADR = a; EEDATA = v;
    EECON1bits.EEPGD = 0; EECON1bits.CFGS = 0; EECON1bits.WREN = 1;
    INTCONbits.GIE = 0;
    EECON2 = 0x55; EECON2 = 0xAA; EECON1bits.WR = 1;
    INTCONbits.GIE = 1;
    while (EECON1bits.WR) { }
    EECON1bits.WREN = 0;
    CLRWDT();
}

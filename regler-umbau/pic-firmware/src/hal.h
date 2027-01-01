/* Hardware-Schnittstelle. hal_pic.c = PIC18F4520, ../sim/hal_pc.c = PC-Simulation */
#ifndef HAL_H
#define HAL_H
#include <stdint.h>
#define KEY_L 1u   /* S61 links  */
#define KEY_M 2u   /* S62 Mitte  */
#define KEY_R 4u   /* S63 rechts */
void     hal_init(void);
void     hal_wdt(void);
uint16_t hal_ms(void);             /* Millisekunden, laeuft nach 65 s um  */
uint8_t  hal_pcf(uint8_t reg, uint8_t *b, uint8_t n, uint8_t rd);  /* PCF8583, 1 = ok */
void     hal_mux(uint8_t t);       /* Fuehler T1..T8 waehlen              */
uint16_t hal_adc8(void);           /* Summe aus 8 Wandlungen, 0..8184     */
uint8_t  hal_keys(void);           /* gedrueckt = 1                       */
uint8_t  hal_e(void);              /* Bit0 = E1, Bit1 = E2                */
void     hal_k41(uint8_t on);
void     hal_led_red(uint8_t on);
void     hal_led3(uint8_t on);
void     hal_irq_off(void);
void     hal_irq_on(void);
void     hal_lcd_init(void);
void     hal_lcd_goto(uint8_t row, uint8_t col);
void     hal_lcd_data(uint8_t c);
int16_t  hal_rx(void);             /* -1 = nichts da                      */
void     hal_tx(uint8_t c);
uint8_t  hal_ee_read(uint8_t a);
void     hal_ee_write(uint8_t a, uint8_t v);
/* wird von der HAL jede Millisekunde im Interrupt aufgerufen (io.c).
   Rueckgabe: Bit0 = Pumpe 1 ein, Bit1 = Pumpe 2 ein                      */
uint8_t  io_tick_1ms(uint8_t e);
/* PWM-Signal fuer Pumpe 1 mit Elektronik, Pin 17 (RC2), 2 kHz, 0..250 = 0..100 % */
extern volatile uint8_t pwm1;
void     hal_pwm(uint8_t on);      /* 0 = Pin hochohmig                   */
#endif

#include <stdint.h>
extern uint32_t s_ms, s_on1, s_on2, s_eew; extern uint8_t s_keys, s_k41, s_red, s_l3, s_o1, s_o2, s_broken;
extern uint8_t s_pcf[256], s_pcf_weg;
extern uint8_t s_ee[256]; extern char s_lcd[2][17]; extern char s_out[]; extern uint16_t s_outn;
extern float pT1, pT2, pT3, pT4, pFlow, pCold;
extern uint8_t s_pwmon;
void s_send(const char *t); void s_tick(void); void app_init(void); void app_loop(void);

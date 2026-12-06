#include "stm32f302x8.h"

/* Reset clocks: HSI 8 MHz, AHB and APB1 undivided. */
enum {
    CLOCK_HZ = 8000000U,
    PWM_HZ = 25000U,
    PWM_TICKS = CLOCK_HZ / PWM_HZ,
    STEP_MS = 5000U
};

static void fan_pwm_init(void)
{
    RCC->AHBENR |= RCC_AHBENR_GPIOBEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;
    (void)RCC->APB1ENR;

    TIM2->PSC = 0U;
    TIM2->ARR = PWM_TICKS - 1U;
    TIM2->CCR3 = PWM_TICKS;
    /* PWM mode 2 keeps PB10 low for CCR3 ticks. The BC337 inverts PB10. */
    TIM2->CCMR2 = TIM_CCMR2_OC3M_2 | TIM_CCMR2_OC3M_1 |
                  TIM_CCMR2_OC3M_0 | TIM_CCMR2_OC3PE;
    TIM2->EGR = TIM_EGR_UG;
    TIM2->CCER = TIM_CCER_CC3E;
    TIM2->CR1 = TIM_CR1_CEN;

    /* NUCLEO D6 is PB10. Alternate function 1 routes TIM2_CH3 to it. */
    GPIOB->AFR[1] = (GPIOB->AFR[1] & ~(0xFU << 8)) | (1U << 8);
    GPIOB->MODER = (GPIOB->MODER & ~GPIO_MODER_MODER10) | GPIO_MODER_MODER10_1;
}

static void wait_ms(uint32_t milliseconds)
{
    SysTick->VAL = 0U;
    for (uint32_t elapsed = 0U; elapsed < milliseconds; ++elapsed) {
        while ((SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk) == 0U) {
        }
    }
}

int main(void)
{
    SysTick->LOAD = CLOCK_HZ / 1000U - 1U;
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | SysTick_CTRL_ENABLE_Msk;
    fan_pwm_init();

    const uint8_t duty_steps[] = {25U};
    for (;;) {
        for (unsigned step = 0U; step < sizeof duty_steps / sizeof duty_steps[0]; ++step) {
            TIM2->CCR3 = PWM_TICKS * duty_steps[step] / 100U;
            wait_ms(STEP_MS);
        }
    }
}

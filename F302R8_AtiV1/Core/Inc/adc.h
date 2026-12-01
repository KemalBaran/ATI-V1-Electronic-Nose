#ifndef __ADC_H__
#define __ADC_H__

#include "stm32f3xx_hal.h"

extern ADC_HandleTypeDef hadc1;

void MX_ADC1_Init(void);

/* USER CODE BEGIN Prototypes */
#include <stdbool.h>

enum {
  MQ3_INDEX,
  MQ4_INDEX,
  MQ5_INDEX,
  MQ135_INDEX,
  MQ137_INDEX,
  MQ_COUNT
};

/* Pair each successful start with one finish in the main loop. */
bool ADC_StartMq(void);
bool ADC_FinishMq(uint16_t values[MQ_COUNT]);
/* USER CODE END Prototypes */

#endif

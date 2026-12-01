#ifndef __DMA_H__
#define __DMA_H__

#include "stm32f3xx_hal.h"

extern DMA_HandleTypeDef hdma_adc1;

void MX_DMA_Init(void);
void DMA_ADC1_Init(ADC_HandleTypeDef *adc);

#endif

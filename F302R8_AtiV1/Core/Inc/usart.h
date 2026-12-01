#ifndef __USART_H__
#define __USART_H__

#include "stm32f3xx_hal.h"

extern UART_HandleTypeDef huart2;

void MX_USART2_UART_Init(void);

/* USER CODE BEGIN Prototypes */
#include <stdbool.h>

void USART2_Write(const char *message);
bool USART2_ReadByte(uint8_t *byte);
/* USER CODE END Prototypes */

#endif

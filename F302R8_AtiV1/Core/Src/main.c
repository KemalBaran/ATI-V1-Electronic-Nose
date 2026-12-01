/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : Main program body
  ******************************************************************************
  * @attention
  *
  * Copyright (c) 2026 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  *
  ******************************************************************************
  */
/* USER CODE END Header */
/* Includes ------------------------------------------------------------------*/
#include "main.h"
#include "adc.h"
#include "dma.h"
#include "i2c.h"
#include "usart.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#include "bme280.h"
#include "clock_rtc.h"
#include <stdbool.h>
#include <stdio.h>

/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */


/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */
#define SAMPLE_PERIOD_MS 60000U
#define BME_RETRY_MS 5000U

/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/
/* USER CODE BEGIN PV */
static BME280 sensor;
static BME280_Reading reading;

/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
static void MX_GPIO_Init(void);
/* USER CODE BEGIN PFP */

/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */
static int parse_time_pair(const char digits[2])
{
  if (digits[0] < '0' || digits[0] > '9' || digits[1] < '0' || digits[1] > '9')
  {
    return -1;
  }
  return (digits[0] - '0') * 10 + (digits[1] - '0');
}

/* The host sends @HH:MM:SS in local time. */
static void receive_clock_command(void)
{
  static char command[8];
  static unsigned length = sizeof command;

  uint8_t byte;
  for (unsigned read = 0; read < 32 && USART2_ReadByte(&byte); ++read)
  {
    if (byte == '@')
    {
      length = 0;
    }
    else if (length < sizeof command)
    {
      command[length++] = (char)byte;
      if (length == sizeof command && command[2] == ':' && command[5] == ':')
      {
        const int hours = parse_time_pair(command);
        const int minutes = parse_time_pair(command + 3);
        const int seconds = parse_time_pair(command + 6);
        if (hours >= 0 && hours < 24 && minutes >= 0 && minutes < 60 &&
            seconds >= 0 && seconds < 60)
        {
          if (ClockRtc_SetTime((uint8_t)hours, (uint8_t)minutes, (uint8_t)seconds))
          {
            USART2_Write("Saat esitlendi.\r\n");
          }
        }
      }
    }
  }

}

static void format_clock(char text[20], uint32_t seconds)
{
  if (seconds != UINT32_MAX)
  {
    snprintf(text, 20, "%02u:%02u:%02u", (unsigned)((seconds / 3600U) % 24U),
             (unsigned)((seconds / 60U) % 60U), (unsigned)(seconds % 60U));
  }
  else
  {
    snprintf(text, 20, "esitleme gerekli");
  }
}

static void send_measurements(const char *time_text, const uint16_t mq[MQ_COUNT],
                              bool mq_valid, bool bme_valid)
{
  char row[256];
  int used;
  if (mq_valid)
  {
    used = snprintf(row, sizeof row,
                    "Saat: %s | MQ-3: %u | MQ-4: %u | MQ-5: %u | MQ-135: %u | MQ-137: %u",
                    time_text,
                    (unsigned)mq[MQ3_INDEX], (unsigned)mq[MQ4_INDEX], (unsigned)mq[MQ5_INDEX],
                    (unsigned)mq[MQ135_INDEX], (unsigned)mq[MQ137_INDEX]);
  }
  else
  {
    used = snprintf(row, sizeof row, "Saat: %s | MQ-3 / MQ-4 / MQ-5 / MQ-135 / MQ-137: okuma hatasi",
                    time_text);
  }
  if (used < 0 || (size_t)used >= sizeof row)
  {
    return;
  }

  if (bme_valid)
  {
    const long temperature = reading.temperature_centi_c;
    const unsigned long magnitude = (unsigned long)(temperature < 0 ? -temperature : temperature);
    const unsigned long humidity = reading.humidity_centi_percent;
    snprintf(row + used, sizeof row - (size_t)used,
             " | BME280: Sicaklik %s%lu.%02lu C, Nem %lu.%02lu %%\r\n",
             temperature < 0 ? "-" : "", magnitude / 100, magnitude % 100,
             humidity / 100, humidity % 100);
  }
  else
  {
    snprintf(row + used, sizeof row - (size_t)used, " | BME280: olcum okunamadi\r\n");
  }
  USART2_Write(row);
}

/* USER CODE END 0 */

/**
  * @brief  The application entry point.
  * @retval int
  */
int main(void)
{

  /* USER CODE BEGIN 1 */

  /* USER CODE END 1 */

  /* MCU Configuration--------------------------------------------------------*/

  /* Reset of all peripherals, Initializes the Flash interface and the Systick. */
  HAL_Init();

  /* USER CODE BEGIN Init */

  /* USER CODE END Init */

  /* Configure the system clock */
  SystemClock_Config();

  /* USER CODE BEGIN SysInit */

  /* USER CODE END SysInit */

  /* Initialize all configured peripherals */
  MX_GPIO_Init();
  MX_DMA_Init();
  MX_ADC1_Init();
  MX_USART2_UART_Init();
  MX_I2C1_Init();
  /* USER CODE BEGIN 2 */
  if (!ClockRtc_Init())
  {
    USART2_Write("RTC baslatilamadi.\r\n");
  }
  else if (ClockRtc_SecondsOfDay() == UINT32_MAX)
  {
    USART2_Write("Guncel saati gonderin (ornegin @14:30:00).\r\n");
  }
  uint16_t mq[MQ_COUNT] = {0};
  bool bme_ready = false;
  uint32_t bme_last_attempt = HAL_GetTick() - BME_RETRY_MS;
  uint32_t last_sample = HAL_GetTick() - SAMPLE_PERIOD_MS;

  /* USER CODE END 2 */

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */
  while (1)
  {
    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */
    receive_clock_command();
    const uint32_t sample_start = HAL_GetTick();
    if (sample_start - last_sample < SAMPLE_PERIOD_MS)
    {
      HAL_Delay(10);
      continue;
    }
    last_sample = sample_start;

    const bool mq_started = ADC_StartMq();
    if (!bme_ready && sample_start - bme_last_attempt >= BME_RETRY_MS)
    {
      bme_last_attempt = sample_start;
      bme_ready = BME280_Init(&sensor, &hi2c1) == HAL_OK;
    }
    bme_ready = bme_ready && BME280_Read(&sensor, &reading) == HAL_OK;
    const bool mq_valid = mq_started && ADC_FinishMq(mq);
    char time_text[20];
    format_clock(time_text, ClockRtc_SecondsOfDay());
    send_measurements(time_text, mq, mq_valid, bme_ready);
    HAL_GPIO_TogglePin(LD2_GPIO_Port, LD2_Pin);
  }
  /* USER CODE END 3 */
}

/**
  * @brief System Clock Configuration
  * @retval None
  */
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};
  RCC_PeriphCLKInitTypeDef PeriphClkInit = {0};

  /** Initializes the RCC Oscillators according to the specified parameters
  * in the RCC_OscInitTypeDef structure.
  */
  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSI;
  RCC_OscInitStruct.HSIState = RCC_HSI_ON;
  RCC_OscInitStruct.HSICalibrationValue = RCC_HSICALIBRATION_DEFAULT;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
  RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSI;
  RCC_OscInitStruct.PLL.PLLMUL = RCC_PLL_MUL16;
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  /** Initializes the CPU, AHB and APB buses clocks
  */
  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK|RCC_CLOCKTYPE_SYSCLK
                              |RCC_CLOCKTYPE_PCLK1|RCC_CLOCKTYPE_PCLK2;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV2;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV1;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_2) != HAL_OK)
  {
    Error_Handler();
  }
  PeriphClkInit.PeriphClockSelection = RCC_PERIPHCLK_I2C1;
  PeriphClkInit.I2c1ClockSelection = RCC_I2C1CLKSOURCE_HSI;
  if (HAL_RCCEx_PeriphCLKConfig(&PeriphClkInit) != HAL_OK)
  {
    Error_Handler();
  }
}

/**
  * @brief GPIO Initialization Function
  * @param None
  * @retval None
  */
static void MX_GPIO_Init(void)
{
  GPIO_InitTypeDef GPIO_InitStruct = {0};
  /* USER CODE BEGIN MX_GPIO_Init_1 */

  /* USER CODE END MX_GPIO_Init_1 */

  /* GPIO Ports Clock Enable */
  __HAL_RCC_GPIOC_CLK_ENABLE();
  __HAL_RCC_GPIOF_CLK_ENABLE();
  __HAL_RCC_GPIOA_CLK_ENABLE();
  __HAL_RCC_GPIOB_CLK_ENABLE();

  /*Configure GPIO pin Output Level */
  HAL_GPIO_WritePin(LD2_GPIO_Port, LD2_Pin, GPIO_PIN_RESET);

  /*Configure GPIO pin : B1_Pin */
  GPIO_InitStruct.Pin = B1_Pin;
  GPIO_InitStruct.Mode = GPIO_MODE_IT_FALLING;
  GPIO_InitStruct.Pull = GPIO_NOPULL;
  HAL_GPIO_Init(B1_GPIO_Port, &GPIO_InitStruct);

  /*Configure GPIO pin : LD2_Pin */
  GPIO_InitStruct.Pin = LD2_Pin;
  GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_PP;
  GPIO_InitStruct.Pull = GPIO_NOPULL;
  GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
  HAL_GPIO_Init(LD2_GPIO_Port, &GPIO_InitStruct);

  /* USER CODE BEGIN MX_GPIO_Init_2 */

  /* USER CODE END MX_GPIO_Init_2 */
}

/* USER CODE BEGIN 4 */

/* USER CODE END 4 */

/**
  * @brief  This function is executed in case of error occurrence.
  * @retval None
  */
void Error_Handler(void)
{
  /* USER CODE BEGIN Error_Handler_Debug */
  /* User can add his own implementation to report the HAL error return state */
  __disable_irq();
  while (1)
  {
  }
  /* USER CODE END Error_Handler_Debug */
}
#ifdef USE_FULL_ASSERT
/**
  * @brief  Reports the name of the source file and the source line number
  *         where the assert_param error has occurred.
  * @param  file: pointer to the source file name
  * @param  line: assert_param error line source number
  * @retval None
  */
void assert_failed(uint8_t *file, uint32_t line)
{
  /* USER CODE BEGIN 6 */
  /* User can add his own implementation to report the file name and line number,
     ex: printf("Wrong parameters value: file %s on line %d\r\n", file, line) */
  /* USER CODE END 6 */
}
#endif /* USE_FULL_ASSERT */

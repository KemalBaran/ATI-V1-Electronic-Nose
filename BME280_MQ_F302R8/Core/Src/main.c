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

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */
typedef struct {
    I2C_HandleTypeDef *bus;
    uint8_t address;
    double t[3];
    double p[9];
    double h[6];
} BME280;

typedef struct {
    int32_t temperature_centi_c;
    uint32_t pressure_pa;
    uint32_t humidity_centi_percent;
} BME280_Reading;

/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */
enum {
  MQ3_INDEX,
  MQ4_INDEX,
  MQ5_INDEX,
  MQ135_INDEX,
  MQ137_INDEX,
  MQ_COUNT
};

#define SAMPLE_PERIOD_MS 1000U
#define BME_RETRY_MS 5000U

/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/
ADC_HandleTypeDef hadc1;

I2C_HandleTypeDef hi2c1;

UART_HandleTypeDef huart2;

/* USER CODE BEGIN PV */
static BME280 sensor;
static BME280_Reading reading;

/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
static void MX_GPIO_Init(void);
static void MX_ADC1_Init(void);
static void MX_USART2_UART_Init(void);
static void MX_I2C1_Init(void);
/* USER CODE BEGIN PFP */

/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */
/* BME280 register interface and calibration. */
enum {
    REG_CALIBRATION = 0x88,
    REG_HUMIDITY_CALIBRATION = 0xE1,
    REG_ID = 0xD0,
    REG_RESET = 0xE0,
    REG_CTRL_HUM = 0xF2,
    REG_STATUS = 0xF3,
    REG_CTRL_MEAS = 0xF4,
    REG_DATA = 0xF7,
    I2C_TIMEOUT_MS = 100,
};

static HAL_StatusTypeDef read_registers(BME280 *sensor, uint8_t reg,
                                        uint8_t *data, uint16_t count)
{
    return HAL_I2C_Mem_Read(sensor->bus, (uint16_t)(sensor->address << 1),
                            reg, I2C_MEMADD_SIZE_8BIT, data, count, I2C_TIMEOUT_MS);
}

static HAL_StatusTypeDef write_register(BME280 *sensor, uint8_t reg, uint8_t value)
{
    return HAL_I2C_Mem_Write(sensor->bus, (uint16_t)(sensor->address << 1),
                             reg, I2C_MEMADD_SIZE_8BIT, &value, 1, I2C_TIMEOUT_MS);
}

static uint16_t unsigned_le16(const uint8_t *data)
{
    return (uint16_t)(data[0] | (data[1] << 8));
}

static int32_t signed_bits(uint16_t value, unsigned bits)
{
    const int32_t sign = 1L << (bits - 1);
    return ((int32_t)value ^ sign) - sign;
}

static uint32_t raw20(const uint8_t *data)
{
    return ((uint32_t)data[0] << 12) | ((uint32_t)data[1] << 4) | (data[2] >> 4);
}

static double clamp(double value, double minimum, double maximum)
{
    if (value < minimum) {
        return minimum;
    }
    if (value > maximum) {
        return maximum;
    }
    return value;
}

static HAL_StatusTypeDef BME280_Init(BME280 *sensor, I2C_HandleTypeDef *bus)
{
    sensor->bus = bus;
    uint8_t id = 0;
    for (sensor->address = 0x76; sensor->address <= 0x77; ++sensor->address) {
        if (read_registers(sensor, REG_ID, &id, 1) == HAL_OK && id == 0x60) {
            break;
        }
    }
    if (sensor->address > 0x77 || write_register(sensor, REG_RESET, 0xB6) != HAL_OK) {
        return HAL_ERROR;
    }
    HAL_Delay(4);

    const uint32_t start = HAL_GetTick();
    uint8_t status;
    do {
        if (read_registers(sensor, REG_STATUS, &status, 1) != HAL_OK) {
            return HAL_ERROR;
        }
        if ((status & 1U) == 0) {
            break;
        }
        HAL_Delay(1);
    } while (HAL_GetTick() - start < 25);
    if (status & 1U) {
        return HAL_TIMEOUT;
    }

    uint8_t calib[26];
    uint8_t hum[7];
    if (read_registers(sensor, REG_CALIBRATION, calib, sizeof calib) != HAL_OK ||
        read_registers(sensor, REG_HUMIDITY_CALIBRATION, hum, sizeof hum) != HAL_OK) {
        return HAL_ERROR;
    }

    sensor->t[0] = unsigned_le16(calib);
    sensor->t[1] = signed_bits(unsigned_le16(calib + 2), 16);
    sensor->t[2] = signed_bits(unsigned_le16(calib + 4), 16);
    sensor->p[0] = unsigned_le16(calib + 6);
    if (sensor->p[0] == 0) {
        return HAL_ERROR;
    }
    for (unsigned i = 1; i < 9; ++i) {
        sensor->p[i] = signed_bits(unsigned_le16(calib + 6 + 2 * i), 16);
    }
    sensor->h[0] = calib[25];
    sensor->h[1] = signed_bits(unsigned_le16(hum), 16);
    sensor->h[2] = hum[2];
    sensor->h[3] = signed_bits((hum[3] << 4) | (hum[4] & 0x0F), 12);
    sensor->h[4] = signed_bits((hum[5] << 4) | (hum[4] >> 4), 12);
    sensor->h[5] = signed_bits(hum[6], 8);

    /* Humidity oversampling x1 takes effect on the next CTRL_MEAS write. */
    return write_register(sensor, REG_CTRL_HUM, 0x01);
}

static HAL_StatusTypeDef BME280_Read(BME280 *sensor, BME280_Reading *reading)
{
    /* Forced conversion, temperature and pressure oversampling x1. */
    if (write_register(sensor, REG_CTRL_MEAS, 0x25) != HAL_OK) {
        return HAL_ERROR;
    }
    HAL_Delay(12);

    uint8_t data[8];
    if (read_registers(sensor, REG_DATA, data, sizeof data) != HAL_OK) {
        return HAL_ERROR;
    }
    const uint32_t raw_p = raw20(data);
    const uint32_t raw_t = raw20(data + 3);
    const uint16_t raw_h = (uint16_t)((data[6] << 8) | data[7]);
    if (raw_p == 0x80000 || raw_t == 0x80000 || raw_h == 0x8000) {
        return HAL_ERROR;
    }

    /* Bosch datasheet sections 4.2.3 and 8.2, with calibration indices from zero. */
    const double *t = sensor->t;
    const double *p = sensor->p;
    const double *h = sensor->h;
    const double delta = raw_t / 131072.0 - t[0] / 8192.0;
    const double fine = 8.0 * delta * t[1] + delta * delta * t[2];
    const double temperature = fine / 5120.0;

    const double offset = fine / 2.0 - 64000.0;
    const double pressure_offset = offset * offset * p[5] / 32768.0
                                   + 2.0 * offset * p[4];
    const double pressure_gain = (p[2] * offset * offset / 524288.0
                                  + p[1] * offset) / 524288.0;
    const double scale = (1.0 + pressure_gain / 32768.0) * p[0];
    if (scale <= 0.0) {
        return HAL_ERROR;
    }
    double pressure = 1048576.0 - raw_p - (pressure_offset / 4.0 + 65536.0 * p[3]) / 4096.0;
    pressure *= 6250.0 / scale;
    pressure += (p[8] * pressure * pressure / 2147483648.0
                 + p[7] * pressure / 32768.0 + p[6]) / 16.0;
    if (pressure < 0.0 || pressure > 150000.0) {
        return HAL_ERROR;
    }

    const double humidity_offset = fine - 76800.0;
    double humidity = (raw_h - 64.0 * h[3] - h[4] * humidity_offset / 16384.0)
        * (h[1] / 65536.0 * (1.0 + h[5] * humidity_offset / 67108864.0
                                    * (1.0 + h[2] * humidity_offset / 67108864.0)));
    humidity *= 1.0 - h[0] * humidity / 524288.0;
    humidity = clamp(humidity, 0.0, 100.0);

    reading->temperature_centi_c = (int32_t)(temperature * 100.0
                                             + (temperature < 0.0 ? -0.5 : 0.5));
    reading->pressure_pa = (uint32_t)(pressure + 0.5);
    reading->humidity_centi_percent = (uint32_t)(humidity * 100.0 + 0.5);
    return HAL_OK;
}

static void serial_write(const char *message)
{
  HAL_UART_Transmit(&huart2, (const uint8_t *)message,
                    (uint16_t)strlen(message), 100);
}

static bool read_mq(uint16_t values[MQ_COUNT])
{
  if (HAL_ADC_Start(&hadc1) != HAL_OK)
  {
    return false;
  }

  bool valid = true;
  for (unsigned i = 0; i < MQ_COUNT; ++i)
  {
    if (HAL_ADC_PollForConversion(&hadc1, 5) != HAL_OK)
    {
      valid = false;
      break;
    }
    values[i] = (uint16_t)HAL_ADC_GetValue(&hadc1);
  }

  return HAL_ADC_Stop(&hadc1) == HAL_OK && valid;
}

static void send_csv(uint32_t sample_ms, const uint16_t mq[MQ_COUNT], bool mq_valid,
                     bool bme_valid)
{
  char row[128];
  int used;
  if (mq_valid)
  {
    used = snprintf(row, sizeof row, "%lu,%u,%u,%u,%u,%u", (unsigned long)sample_ms,
                    (unsigned)mq[MQ3_INDEX], (unsigned)mq[MQ4_INDEX], (unsigned)mq[MQ5_INDEX],
                    (unsigned)mq[MQ135_INDEX], (unsigned)mq[MQ137_INDEX]);
  }
  else
  {
    used = snprintf(row, sizeof row, "%lu,,,,,", (unsigned long)sample_ms);
  }
  if (used < 0 || (size_t)used >= sizeof row)
  {
    return;
  }

  if (bme_valid)
  {
    const long temperature = reading.temperature_centi_c;
    const unsigned long magnitude = (unsigned long)(temperature < 0 ? -temperature : temperature);
    const unsigned long pressure = reading.pressure_pa;
    const unsigned long humidity = reading.humidity_centi_percent;
    snprintf(row + used, sizeof row - (size_t)used, ",%s%lu.%02lu,%lu.%02lu,%lu.%02lu\r\n",
             temperature < 0 ? "-" : "", magnitude / 100, magnitude % 100,
             pressure / 100, pressure % 100, humidity / 100, humidity % 100);
  }
  else
  {
    snprintf(row + used, sizeof row - (size_t)used, ",,,\r\n");
  }
  serial_write(row);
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
  MX_ADC1_Init();
  MX_USART2_UART_Init();
  MX_I2C1_Init();
  /* USER CODE BEGIN 2 */
  if (HAL_ADCEx_Calibration_Start(&hadc1, ADC_SINGLE_ENDED) != HAL_OK)
  {
    Error_Handler();
  }
  serial_write("ms,mq3_adc,mq4_adc,mq5_adc,mq135_adc,mq137_adc,bme_temp_c,bme_pressure_hpa,bme_humidity_pct\r\n");
  uint16_t mq[MQ_COUNT] = {0};
  bool bme_ready = false;
  uint32_t bme_last_attempt = HAL_GetTick() - BME_RETRY_MS;

  /* USER CODE END 2 */

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */
  while (1)
  {
    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */
    const uint32_t sample_start = HAL_GetTick();
    const bool mq_valid = read_mq(mq);
    if (!bme_ready && sample_start - bme_last_attempt >= BME_RETRY_MS)
    {
      bme_last_attempt = sample_start;
      bme_ready = BME280_Init(&sensor, &hi2c1) == HAL_OK;
    }
    bme_ready = bme_ready && BME280_Read(&sensor, &reading) == HAL_OK;
    send_csv(sample_start, mq, mq_valid, bme_ready);
    HAL_GPIO_TogglePin(LD2_GPIO_Port, LD2_Pin);
    const uint32_t elapsed = HAL_GetTick() - sample_start;
    if (elapsed < SAMPLE_PERIOD_MS)
    {
      HAL_Delay(SAMPLE_PERIOD_MS - elapsed);
    }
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

static void MX_ADC1_Init(void)
{
  /* USER CODE BEGIN ADC1_Init 0 */
  /* USER CODE END ADC1_Init 0 */

  ADC_ChannelConfTypeDef config = {0};
  /* USER CODE BEGIN ADC1_Init 1 */
  /* USER CODE END ADC1_Init 1 */

  hadc1.Instance = ADC1;
  hadc1.Init.ClockPrescaler = ADC_CLOCK_SYNC_PCLK_DIV2;
  hadc1.Init.Resolution = ADC_RESOLUTION_12B;
  hadc1.Init.DataAlign = ADC_DATAALIGN_RIGHT;
  hadc1.Init.ScanConvMode = ADC_SCAN_ENABLE;
  hadc1.Init.EOCSelection = ADC_EOC_SINGLE_CONV;
  hadc1.Init.LowPowerAutoWait = ENABLE;
  hadc1.Init.ContinuousConvMode = DISABLE;
  hadc1.Init.NbrOfConversion = MQ_COUNT;
  hadc1.Init.DiscontinuousConvMode = DISABLE;
  hadc1.Init.ExternalTrigConv = ADC_SOFTWARE_START;
  hadc1.Init.ExternalTrigConvEdge = ADC_EXTERNALTRIGCONVEDGE_NONE;
  hadc1.Init.DMAContinuousRequests = DISABLE;
  hadc1.Init.Overrun = ADC_OVR_DATA_PRESERVED;
  if (HAL_ADC_Init(&hadc1) != HAL_OK)
  {
    Error_Handler();
  }

  /* Match the ADC ranks to the order of the MQ columns in the CSV. */
  static const uint32_t channels[MQ_COUNT] = {
    [MQ3_INDEX]   = ADC_CHANNEL_1,  /* PA0 */
    [MQ4_INDEX]   = ADC_CHANNEL_6,  /* PC0 */
    [MQ5_INDEX]   = ADC_CHANNEL_11, /* PB0 */
    [MQ135_INDEX] = ADC_CHANNEL_2,  /* PA1 */
    [MQ137_INDEX] = ADC_CHANNEL_5   /* PA4 */
  };
  static const uint32_t ranks[MQ_COUNT] = {
    ADC_REGULAR_RANK_1, ADC_REGULAR_RANK_2, ADC_REGULAR_RANK_3,
    ADC_REGULAR_RANK_4, ADC_REGULAR_RANK_5
  };
  config.SamplingTime = ADC_SAMPLETIME_601CYCLES_5;
  config.SingleDiff = ADC_SINGLE_ENDED;
  config.OffsetNumber = ADC_OFFSET_NONE;
  for (unsigned i = 0; i < MQ_COUNT; ++i)
  {
    config.Channel = channels[i];
    config.Rank = ranks[i];
    if (HAL_ADC_ConfigChannel(&hadc1, &config) != HAL_OK)
    {
      Error_Handler();
    }
  }

  /* USER CODE BEGIN ADC1_Init 2 */
  /* USER CODE END ADC1_Init 2 */
}

/**
  * @brief I2C1 Initialization Function
  * @param None
  * @retval None
  */
static void MX_I2C1_Init(void)
{

  /* USER CODE BEGIN I2C1_Init 0 */

  /* USER CODE END I2C1_Init 0 */

  /* USER CODE BEGIN I2C1_Init 1 */

  /* USER CODE END I2C1_Init 1 */
  hi2c1.Instance = I2C1;
  hi2c1.Init.Timing = 0x00201D2B;
  hi2c1.Init.OwnAddress1 = 0;
  hi2c1.Init.AddressingMode = I2C_ADDRESSINGMODE_7BIT;
  hi2c1.Init.DualAddressMode = I2C_DUALADDRESS_DISABLE;
  hi2c1.Init.OwnAddress2 = 0;
  hi2c1.Init.OwnAddress2Masks = I2C_OA2_NOMASK;
  hi2c1.Init.GeneralCallMode = I2C_GENERALCALL_DISABLE;
  hi2c1.Init.NoStretchMode = I2C_NOSTRETCH_DISABLE;
  if (HAL_I2C_Init(&hi2c1) != HAL_OK)
  {
    Error_Handler();
  }

  /** Configure Analogue filter
  */
  if (HAL_I2CEx_ConfigAnalogFilter(&hi2c1, I2C_ANALOGFILTER_ENABLE) != HAL_OK)
  {
    Error_Handler();
  }

  /** Configure Digital filter
  */
  if (HAL_I2CEx_ConfigDigitalFilter(&hi2c1, 0) != HAL_OK)
  {
    Error_Handler();
  }
  /* USER CODE BEGIN I2C1_Init 2 */

  /* USER CODE END I2C1_Init 2 */

}

/**
  * @brief USART2 Initialization Function
  * @param None
  * @retval None
  */
static void MX_USART2_UART_Init(void)
{

  /* USER CODE BEGIN USART2_Init 0 */

  /* USER CODE END USART2_Init 0 */

  /* USER CODE BEGIN USART2_Init 1 */

  /* USER CODE END USART2_Init 1 */
  huart2.Instance = USART2;
  huart2.Init.BaudRate = 115200;
  huart2.Init.WordLength = UART_WORDLENGTH_8B;
  huart2.Init.StopBits = UART_STOPBITS_1;
  huart2.Init.Parity = UART_PARITY_NONE;
  huart2.Init.Mode = UART_MODE_TX_RX;
  huart2.Init.HwFlowCtl = UART_HWCONTROL_NONE;
  huart2.Init.OverSampling = UART_OVERSAMPLING_16;
  huart2.Init.OneBitSampling = UART_ONE_BIT_SAMPLE_DISABLE;
  huart2.AdvancedInit.AdvFeatureInit = UART_ADVFEATURE_NO_INIT;
  if (HAL_UART_Init(&huart2) != HAL_OK)
  {
    Error_Handler();
  }
  /* USER CODE BEGIN USART2_Init 2 */

  /* USER CODE END USART2_Init 2 */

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

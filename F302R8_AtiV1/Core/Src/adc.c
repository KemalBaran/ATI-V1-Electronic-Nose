#include "adc.h"
#include "dma.h"
#include "main.h"

ADC_HandleTypeDef hadc1;

/* USER CODE BEGIN 0 */
#define ADC_DMA_TIMEOUT_MS 10U

/* HAL takes a uint32_t pointer, but the DMA accesses 16-bit samples. */
static _Alignas(uint32_t) volatile uint16_t mq_dma[MQ_COUNT];
static volatile HAL_StatusTypeDef mq_transfer;
static uint32_t mq_start_ms;
/* USER CODE END 0 */

void MX_ADC1_Init(void)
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
  hadc1.Init.EOCSelection = ADC_EOC_SEQ_CONV;
  hadc1.Init.LowPowerAutoWait = DISABLE;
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
  if (HAL_ADCEx_Calibration_Start(&hadc1, ADC_SINGLE_ENDED) != HAL_OK)
  {
    Error_Handler();
  }
  /* USER CODE END ADC1_Init 2 */
}

void HAL_ADC_MspInit(ADC_HandleTypeDef *hadc)
{
  if (hadc->Instance == ADC1)
  {
    __HAL_RCC_ADC1_CLK_ENABLE();
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_GPIOC_CLK_ENABLE();

    GPIO_InitTypeDef pins = {0};
    pins.Mode = GPIO_MODE_ANALOG;
    pins.Pull = GPIO_NOPULL;
    pins.Pin = GPIO_PIN_0 | GPIO_PIN_1 | GPIO_PIN_4;
    HAL_GPIO_Init(GPIOA, &pins);
    pins.Pin = GPIO_PIN_0;
    HAL_GPIO_Init(GPIOB, &pins);
    HAL_GPIO_Init(GPIOC, &pins);

    DMA_ADC1_Init(hadc);
    HAL_NVIC_SetPriority(ADC1_IRQn, 0, 0);
    HAL_NVIC_EnableIRQ(ADC1_IRQn);
  }
}

void HAL_ADC_MspDeInit(ADC_HandleTypeDef *hadc)
{
  if (hadc->Instance == ADC1)
  {
    HAL_NVIC_DisableIRQ(ADC1_IRQn);
    HAL_DMA_DeInit(hadc->DMA_Handle);
    __HAL_RCC_ADC1_CLK_DISABLE();
    HAL_GPIO_DeInit(GPIOA, GPIO_PIN_0 | GPIO_PIN_1 | GPIO_PIN_4);
    HAL_GPIO_DeInit(GPIOB, GPIO_PIN_0);
    HAL_GPIO_DeInit(GPIOC, GPIO_PIN_0);
  }
}

/* USER CODE BEGIN 1 */
bool ADC_StartMq(void)
{
  mq_transfer = HAL_BUSY;
  mq_start_ms = HAL_GetTick();
  if (HAL_ADC_Start_DMA(&hadc1, (uint32_t *)(uintptr_t)mq_dma, MQ_COUNT) != HAL_OK)
  {
    HAL_ADC_Stop_DMA(&hadc1);
    return false;
  }
  return true;
}

bool ADC_FinishMq(uint16_t values[MQ_COUNT])
{
  while (mq_transfer == HAL_BUSY && HAL_GetTick() - mq_start_ms < ADC_DMA_TIMEOUT_MS)
  {
    /* A DMA interrupt completes the transfer. */
  }

  if (HAL_ADC_Stop_DMA(&hadc1) != HAL_OK || mq_transfer != HAL_OK ||
      HAL_ADC_GetError(&hadc1) != HAL_ADC_ERROR_NONE)
  {
    return false;
  }
  for (unsigned i = 0; i < MQ_COUNT; ++i)
  {
    values[i] = mq_dma[i];
  }
  return true;
}

void HAL_ADC_ConvCpltCallback(ADC_HandleTypeDef *adc)
{
  if (adc == &hadc1)
  {
    mq_transfer = HAL_OK;
  }
}

void HAL_ADC_ErrorCallback(ADC_HandleTypeDef *adc)
{
  if (adc == &hadc1)
  {
    mq_transfer = HAL_ERROR;
  }
}
/* USER CODE END 1 */

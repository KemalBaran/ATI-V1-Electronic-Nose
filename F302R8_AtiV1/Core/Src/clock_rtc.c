#include "clock_rtc.h"
#include "stm32f3xx_hal.h"

#define RTC_SYNC_MARKER 0x41544931U

static RTC_HandleTypeDef clock_rtc;
static bool rtc_ready;

bool ClockRtc_Init(void)
{
  __HAL_RCC_PWR_CLK_ENABLE();
  HAL_PWR_EnableBkUpAccess();

  const uint32_t previous_source = __HAL_RCC_GET_RTC_SOURCE();
  RCC_OscInitTypeDef oscillator = {0};
  uint32_t source = RCC_RTCCLKSOURCE_LSE;
  oscillator.OscillatorType = RCC_OSCILLATORTYPE_LSE;
  oscillator.LSEState = RCC_LSE_ON;
  if (previous_source == RCC_RTCCLKSOURCE_LSI || HAL_RCC_OscConfig(&oscillator) != HAL_OK)
  {
    oscillator.OscillatorType = RCC_OSCILLATORTYPE_LSI;
    oscillator.LSIState = RCC_LSI_ON;
    if (HAL_RCC_OscConfig(&oscillator) != HAL_OK)
    {
      return false;
    }
    source = RCC_RTCCLKSOURCE_LSI;
  }

  RCC_PeriphCLKInitTypeDef clock = {0};
  clock.PeriphClockSelection = RCC_PERIPHCLK_RTC;
  clock.RTCClockSelection = source;
  if (HAL_RCCEx_PeriphCLKConfig(&clock) != HAL_OK)
  {
    return false;
  }
  __HAL_RCC_RTC_ENABLE();

  clock_rtc.Instance = RTC;
  clock_rtc.Init.HourFormat = RTC_HOURFORMAT_24;
  clock_rtc.Init.AsynchPrediv = 127U;
  clock_rtc.Init.SynchPrediv = source == RCC_RTCCLKSOURCE_LSE ? 255U : 311U;
  clock_rtc.Init.OutPut = RTC_OUTPUT_DISABLE;
  clock_rtc.Init.OutPutPolarity = RTC_OUTPUT_POLARITY_HIGH;
  clock_rtc.Init.OutPutType = RTC_OUTPUT_TYPE_OPENDRAIN;

  /* A software reset leaves the RTC and backup registers running. */
  if (HAL_RTCEx_BKUPRead(&clock_rtc, RTC_BKP_DR0) == RTC_SYNC_MARKER)
  {
    rtc_ready = HAL_RTC_WaitForSynchro(&clock_rtc) == HAL_OK;
  }
  else
  {
    rtc_ready = HAL_RTC_Init(&clock_rtc) == HAL_OK;
  }
  return rtc_ready;
}

bool ClockRtc_SetTime(uint8_t hours, uint8_t minutes, uint8_t seconds)
{
  if (!rtc_ready || hours >= 24 || minutes >= 60 || seconds >= 60)
  {
    return false;
  }
  RTC_TimeTypeDef time = {0};
  time.Hours = hours;
  time.Minutes = minutes;
  time.Seconds = seconds;
  if (HAL_RTC_SetTime(&clock_rtc, &time, RTC_FORMAT_BIN) != HAL_OK)
  {
    return false;
  }
  HAL_RTCEx_BKUPWrite(&clock_rtc, RTC_BKP_DR0, RTC_SYNC_MARKER);
  return true;
}

uint32_t ClockRtc_SecondsOfDay(void)
{
  if (!rtc_ready || HAL_RTCEx_BKUPRead(&clock_rtc, RTC_BKP_DR0) != RTC_SYNC_MARKER)
  {
    return UINT32_MAX;
  }
  RTC_TimeTypeDef time;
  RTC_DateTypeDef date;
  if (HAL_RTC_GetTime(&clock_rtc, &time, RTC_FORMAT_BIN) != HAL_OK)
  {
    return UINT32_MAX;
  }
  /* Reading the date releases the RTC calendar shadow registers. */
  if (HAL_RTC_GetDate(&clock_rtc, &date, RTC_FORMAT_BIN) != HAL_OK)
  {
    return UINT32_MAX;
  }
  return time.Hours * 3600U + time.Minutes * 60U + time.Seconds;
}

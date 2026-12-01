#ifndef CLOCK_RTC_H
#define CLOCK_RTC_H

#include <stdbool.h>
#include <stdint.h>

bool ClockRtc_Init(void);
bool ClockRtc_SetTime(uint8_t hours, uint8_t minutes, uint8_t seconds);
uint32_t ClockRtc_SecondsOfDay(void);

#endif

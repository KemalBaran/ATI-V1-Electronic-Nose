#ifndef BME280_H
#define BME280_H

#include "stm32f3xx_hal.h"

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

HAL_StatusTypeDef BME280_Init(BME280 *sensor, I2C_HandleTypeDef *bus);
HAL_StatusTypeDef BME280_Read(BME280 *sensor, BME280_Reading *reading);

#endif

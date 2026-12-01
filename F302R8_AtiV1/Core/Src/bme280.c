#include "bme280.h"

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

HAL_StatusTypeDef BME280_Init(BME280 *sensor, I2C_HandleTypeDef *bus)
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

HAL_StatusTypeDef BME280_Read(BME280 *sensor, BME280_Reading *reading)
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

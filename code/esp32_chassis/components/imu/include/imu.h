#pragma once

#include <stdint.h>

#include "esp_err.h"

typedef struct {
    int16_t accel_raw[3];
    int16_t gyro_raw[3];
    float accel_g[3];
    float gyro_dps[3];
} imu_sample_t;

/* Initializes the onboard ICM-42670-P on I2C0, 400 kHz. */
esp_err_t imu_init(void);
/* Returns raw and scaled measurements; accel is g, gyro is degrees/second. */
esp_err_t imu_read(imu_sample_t *sample);

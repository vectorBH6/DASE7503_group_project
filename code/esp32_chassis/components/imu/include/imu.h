#pragma once

#include <stdbool.h>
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

/* Alternative to raw access: starts the sole I2C owner. Calibration and
 * sensor recovery run in its task. Keep the chassis still on level ground
 * for about two seconds after startup or a sensor interruption. */
esp_err_t imu_heading_start(void);
/* Nonblocking coherent snapshot, CCW positive, unwrapped radians. Subtract
 * two readings only within one epoch. Returns false before calibration or
 * when the latest observation is over 100 ms old. A missed poll does not
 * advance the timestamp or yaw. All outputs are required. */
bool imu_heading_read(double *yaw_rad, float *rate_rad_s, uint32_t *epoch);
/* Same snapshot, with age in microseconds from the observation that
 * produced yaw/rate. Reports INT64_MAX if the source has no timestamp. */
bool imu_heading_read_with_age(double *yaw_rad, float *rate_rad_s, uint32_t *epoch, int64_t *age_us);
/* Most recent interruption or initialization failure since boot, retained
 * across recovery. ESP_OK until the first failure. ESP_ERR_NOT_FINISHED
 * means the sensor still had no new data when the freshness limit expired. */
esp_err_t imu_heading_last_error(void);

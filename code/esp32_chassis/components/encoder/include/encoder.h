#pragma once

#include <stdint.h>

#include "esp_err.h"

typedef enum {
    ENCODER_M1 = 0,
    ENCODER_M2,
    ENCODER_M3,
    ENCODER_M4,
    ENCODER_COUNT,
} encoder_id_t;

/* Counts are raw quadrature edges; wheel sign, CPR and gearbox scaling are uncalibrated. */
esp_err_t encoder_init(void);
esp_err_t encoder_get_count(encoder_id_t encoder, int32_t *count);
esp_err_t encoder_get_counts(int32_t counts[ENCODER_COUNT]);
esp_err_t encoder_clear(encoder_id_t encoder);
esp_err_t encoder_clear_all(void);

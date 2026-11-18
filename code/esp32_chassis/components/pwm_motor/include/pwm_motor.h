#pragma once

#include <stdint.h>

#include "esp_err.h"

typedef enum {
    PWM_MOTOR_M1 = 0,
    PWM_MOTOR_M2,
    PWM_MOTOR_M3,
    PWM_MOTOR_M4,
    PWM_MOTOR_COUNT,
} pwm_motor_id_t;

/* H-bridge input labels only; their wheel-direction polarity is not calibrated. */
typedef enum {
    PWM_MOTOR_INPUT_A = 0,
    PWM_MOTOR_INPUT_B,
} pwm_motor_input_t;

esp_err_t pwm_motor_init(void);
esp_err_t pwm_motor_set_input_duty_permille(pwm_motor_id_t motor,
                                             pwm_motor_input_t input,
                                             uint16_t duty_permille);
esp_err_t pwm_motor_stop(pwm_motor_id_t motor);
esp_err_t pwm_motor_stop_all(void);

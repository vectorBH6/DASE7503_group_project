#pragma once

#include <stdint.h>

#include "esp_err.h"

typedef enum {
    SERVO_S1 = 0,
    SERVO_S2,
    SERVO_COUNT,
} servo_id_t;

/* MG996R mapping verified on this board: 0..180 degrees corresponds to 500..2500 us. */
esp_err_t servo_init(void);
esp_err_t servo_set_pulse_us(servo_id_t servo, uint32_t pulse_us);
esp_err_t servo_set_angle_deg(servo_id_t servo, uint16_t angle_deg);
/* Non-blocking 50 Hz trajectory with a 90 deg/s default speed. */
esp_err_t servo_move_smooth_deg(servo_id_t servo, uint16_t angle_deg);
/* Maximum speed 1..180 deg/s, with fixed acceleration/deceleration limiting.
 * The first command starts from assumed neutral (1500 us), not measured pose. */
esp_err_t servo_move_smooth_deg_at_speed(servo_id_t servo, uint16_t angle_deg,
                                         float speed_deg_s);
esp_err_t servo_get_pulse_us(servo_id_t servo, uint32_t *pulse_us);
esp_err_t servo_get_target_pulse_us(servo_id_t servo, uint32_t *pulse_us);
/* Cancel a sweep and retain each currently commanded PWM output. */
esp_err_t servo_hold_all(void);
esp_err_t servo_disable(servo_id_t servo);
esp_err_t servo_disable_all(void);

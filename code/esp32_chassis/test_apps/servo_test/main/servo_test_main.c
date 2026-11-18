#include <inttypes.h>
#include <stddef.h>
#include <stdio.h>

#include "esp_err.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "servo.h"

#define SERVO_CALIBRATION_STEP_US 25

static const char *TAG = "servo_test";
static const uint16_t s_test_angles_deg[] = {0, 45, 90, 135, 180};

static void set_angle(servo_id_t servo, size_t position)
{
    const uint16_t angle = s_test_angles_deg[position];
    ESP_ERROR_CHECK(servo_set_angle_deg(servo, angle));
    uint32_t pulse_us = 0;
    ESP_ERROR_CHECK(servo_get_pulse_us(servo, &pulse_us));
    ESP_LOGI(TAG, "S%d angle %u deg -> %" PRIu32 " us", (int)servo + 1, angle, pulse_us);
}

static void adjust_pulse(servo_id_t servo, int32_t delta_us)
{
    uint32_t current = 0;
    ESP_ERROR_CHECK(servo_get_pulse_us(servo, &current));
    const int32_t next = (int32_t)current + delta_us;
    if (next < 500 || next > 2500) {
        ESP_LOGW(TAG, "S%d calibrated pulse limit reached; no change", (int)servo + 1);
        return;
    }
    ESP_ERROR_CHECK(servo_set_pulse_us(servo, (uint32_t)next));
    ESP_LOGI(TAG, "S%d pulse=%" PRId32 " us (verified range 500-2500 us)",
             (int)servo + 1, next);
}

void app_main(void)
{
    ESP_ERROR_CHECK(servo_init());
    ESP_LOGI(TAG, "S1/S2 configured at 50 Hz; both signals remain low until commanded.");
    ESP_LOGI(TAG, "S1: 1-5 select 0,45,90,135,180 deg; S2: a-e select the same angles.");
    ESP_LOGI(TAG, "Calibration: q/w adjust S1 -/+25 us; o/p adjust S2 -/+25 us.");
    ESP_LOGI(TAG, "Verified map: 0-180 deg -> 500-2500 us; x forces both signals low.");

    while (true) {
        const int command = getchar();
        if (command == EOF) {
            vTaskDelay(pdMS_TO_TICKS(20));
            continue;
        }
        switch (command) {
        case '1': case '2': case '3': case '4': case '5':
            set_angle(SERVO_S1, (size_t)(command - '1'));
            break;
        case 'a': case 'b': case 'c': case 'd': case 'e':
            set_angle(SERVO_S2, (size_t)(command - 'a'));
            break;
        case 'q': case 'Q': adjust_pulse(SERVO_S1, -SERVO_CALIBRATION_STEP_US); break;
        case 'w': case 'W': adjust_pulse(SERVO_S1, SERVO_CALIBRATION_STEP_US); break;
        case 'o': case 'O': adjust_pulse(SERVO_S2, -SERVO_CALIBRATION_STEP_US); break;
        case 'p': case 'P': adjust_pulse(SERVO_S2, SERVO_CALIBRATION_STEP_US); break;
        case 'x': case 'X': ESP_ERROR_CHECK(servo_disable_all()); break;
        case '\r': case '\n': break;
        default: ESP_LOGW(TAG, "Unknown key; use 1-5, a-e, q/w, o/p, or x."); break;
        }
    }
}

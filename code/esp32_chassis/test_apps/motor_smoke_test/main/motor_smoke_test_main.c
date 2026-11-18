#include <stdio.h>

#include "esp_err.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "pwm_motor.h"

#define MOTOR_TEST_DUTY_PERMILLE 600U
#define MOTOR_TEST_DURATION_MS 500U

static const char *TAG = "motor_smoke_test";

static void pulse_motor(pwm_motor_id_t motor, pwm_motor_input_t input)
{
    ESP_ERROR_CHECK(pwm_motor_stop_all());
    ESP_LOGW(TAG, "M%d input %c: %u.%u%% PWM for %u ms",
             (int)motor + 1, input == PWM_MOTOR_INPUT_A ? 'A' : 'B',
             MOTOR_TEST_DUTY_PERMILLE / 10, MOTOR_TEST_DUTY_PERMILLE % 10,
             MOTOR_TEST_DURATION_MS);
    ESP_ERROR_CHECK(pwm_motor_set_input_duty_permille(motor, input,
                                                       MOTOR_TEST_DUTY_PERMILLE));
    vTaskDelay(pdMS_TO_TICKS(MOTOR_TEST_DURATION_MS));
    ESP_ERROR_CHECK(pwm_motor_stop_all());
    ESP_LOGI(TAG, "M%d pulse complete; all motor outputs are off", (int)motor + 1);
}

void app_main(void)
{
    ESP_ERROR_CHECK(pwm_motor_init());
    ESP_LOGI(TAG, "Motor test ready. All PWM outputs start at 0%%.");
    ESP_LOGI(TAG, "Commands 1-4 pulse M1-M4 input A; a-d pulse M1-M4 input B.");
    ESP_LOGI(TAG, "Each command runs one motor at 60%% for 500 ms, then stops all.");
    ESP_LOGI(TAG, "Press s to stop all outputs. A/B direction polarity is not calibrated.");

    while (true) {
        const int command = getchar();
        if (command == EOF) {
            ESP_ERROR_CHECK(pwm_motor_stop_all());
            vTaskDelay(pdMS_TO_TICKS(20));
            continue;
        }
        if (command >= '1' && command <= '4') {
            pulse_motor((pwm_motor_id_t)(command - '1'), PWM_MOTOR_INPUT_A);
        } else if (command >= 'a' && command <= 'd') {
            pulse_motor((pwm_motor_id_t)(command - 'a'), PWM_MOTOR_INPUT_B);
        } else if (command == 's' || command == 'S') {
            ESP_ERROR_CHECK(pwm_motor_stop_all());
            ESP_LOGW(TAG, "STOP: all motor outputs are off");
        } else if (command != '\r' && command != '\n') {
            ESP_LOGW(TAG, "Unknown key. Use 1-4, a-d, or s.");
        }
    }
}

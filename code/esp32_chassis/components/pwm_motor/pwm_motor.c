#include "pwm_motor.h"

#include <stdbool.h>

#include "board_pins.h"
#include "driver/ledc.h"

#define MOTOR_PWM_HZ 25000
#define MOTOR_PWM_RESOLUTION LEDC_TIMER_10_BIT
#define MOTOR_PWM_MAX_DUTY ((1U << 10) - 1U)

typedef struct {
    gpio_num_t pin_a;
    gpio_num_t pin_b;
    ledc_channel_t channel_a;
    ledc_channel_t channel_b;
} motor_output_t;

static const motor_output_t s_motors[PWM_MOTOR_COUNT] = {
    {BOARD_M1_PWM_A_GPIO, BOARD_M1_PWM_B_GPIO, LEDC_CHANNEL_0, LEDC_CHANNEL_1},
    {BOARD_M2_PWM_A_GPIO, BOARD_M2_PWM_B_GPIO, LEDC_CHANNEL_2, LEDC_CHANNEL_3},
    {BOARD_M3_PWM_A_GPIO, BOARD_M3_PWM_B_GPIO, LEDC_CHANNEL_4, LEDC_CHANNEL_5},
    {BOARD_M4_PWM_A_GPIO, BOARD_M4_PWM_B_GPIO, LEDC_CHANNEL_6, LEDC_CHANNEL_7},
};

static bool s_initialized;

static esp_err_t set_channel_duty(ledc_channel_t channel, uint32_t duty)
{
    esp_err_t err = ledc_set_duty(LEDC_LOW_SPEED_MODE, channel, duty);
    if (err != ESP_OK) return err;
    return ledc_update_duty(LEDC_LOW_SPEED_MODE, channel);
}

esp_err_t pwm_motor_init(void)
{
    if (s_initialized) return ESP_OK;

    const ledc_timer_config_t timer = {
        .speed_mode = LEDC_LOW_SPEED_MODE,
        .duty_resolution = MOTOR_PWM_RESOLUTION,
        .timer_num = LEDC_TIMER_0,
        .freq_hz = MOTOR_PWM_HZ,
        .clk_cfg = LEDC_AUTO_CLK,
    };
    esp_err_t err = ledc_timer_config(&timer);
    if (err != ESP_OK) return err;

    for (int i = 0; i < PWM_MOTOR_COUNT; ++i) {
        const ledc_channel_config_t channel_configs[] = {
            {.gpio_num = s_motors[i].pin_a, .speed_mode = LEDC_LOW_SPEED_MODE,
             .channel = s_motors[i].channel_a, .intr_type = LEDC_INTR_DISABLE,
             .timer_sel = LEDC_TIMER_0, .duty = 0, .hpoint = 0},
            {.gpio_num = s_motors[i].pin_b, .speed_mode = LEDC_LOW_SPEED_MODE,
             .channel = s_motors[i].channel_b, .intr_type = LEDC_INTR_DISABLE,
             .timer_sel = LEDC_TIMER_0, .duty = 0, .hpoint = 0},
        };
        for (size_t j = 0; j < sizeof(channel_configs) / sizeof(channel_configs[0]); ++j) {
            err = ledc_channel_config(&channel_configs[j]);
            if (err != ESP_OK) return err;
        }
    }

    s_initialized = true;
    return pwm_motor_stop_all();
}

esp_err_t pwm_motor_set_input_duty_permille(pwm_motor_id_t motor,
                                             pwm_motor_input_t input,
                                             uint16_t duty_permille)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    if (motor < 0 || motor >= PWM_MOTOR_COUNT ||
        (input != PWM_MOTOR_INPUT_A && input != PWM_MOTOR_INPUT_B) ||
        duty_permille > 1000) return ESP_ERR_INVALID_ARG;

    const motor_output_t *output = &s_motors[motor];
    const ledc_channel_t active = input == PWM_MOTOR_INPUT_A ? output->channel_a : output->channel_b;
    const ledc_channel_t inactive = input == PWM_MOTOR_INPUT_A ? output->channel_b : output->channel_a;
    const uint32_t duty = MOTOR_PWM_MAX_DUTY * duty_permille / 1000U;

    /* Break-before-make: make the opposite H-bridge input inactive first. */
    esp_err_t err = set_channel_duty(inactive, 0);
    if (err != ESP_OK) return err;
    return set_channel_duty(active, duty);
}

esp_err_t pwm_motor_stop(pwm_motor_id_t motor)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    if (motor < 0 || motor >= PWM_MOTOR_COUNT) return ESP_ERR_INVALID_ARG;
    esp_err_t err = set_channel_duty(s_motors[motor].channel_a, 0);
    const esp_err_t err_b = set_channel_duty(s_motors[motor].channel_b, 0);
    return err != ESP_OK ? err : err_b;
}

esp_err_t pwm_motor_stop_all(void)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    esp_err_t first_error = ESP_OK;
    for (int i = 0; i < PWM_MOTOR_COUNT; ++i) {
        esp_err_t err = pwm_motor_stop((pwm_motor_id_t)i);
        if (first_error == ESP_OK && err != ESP_OK) first_error = err;
    }
    return first_error;
}

#include "servo.h"

#include <stdbool.h>
#include <math.h>

#include "board_pins.h"
#include "driver/mcpwm_prelude.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"

#define SERVO_PWM_FREQUENCY_HZ 50
#define SERVO_TIMEBASE_RESOLUTION_HZ 1000000
#define SERVO_TIMEBASE_PERIOD_TICKS (SERVO_TIMEBASE_RESOLUTION_HZ / SERVO_PWM_FREQUENCY_HZ)
#define SERVO_MIN_PULSE_US 500
#define SERVO_MAX_PULSE_US 2500
#define SERVO_MCPWM_GROUP 1
#define SERVO_INTERPOLATION_PERIOD_MS 20
#define SERVO_DEFAULT_SPEED_DEG_S 90.0f
#define SERVO_MIN_SPEED_DEG_S 1.0f
#define SERVO_MAX_SPEED_DEG_S 180.0f
#define SERVO_ACCELERATION_DEG_S2 180.0f
#define SERVO_US_PER_DEG ((float)(SERVO_MAX_PULSE_US - SERVO_MIN_PULSE_US) / 180.0f)
#define SERVO_STEP_S ((float)SERVO_INTERPOLATION_PERIOD_MS / 1000.0f)
#define SERVO_TASK_STACK_BYTES 3072
#define SERVO_TASK_PRIORITY 4

typedef struct {
    gpio_num_t gpio;
    mcpwm_timer_handle_t timer;
    mcpwm_oper_handle_t oper;
    mcpwm_cmpr_handle_t comparator;
    mcpwm_gen_handle_t generator;
    uint32_t pulse_us;
    uint32_t target_pulse_us;
    float position_us;
    float velocity_us_s;
    float max_speed_us_s;
    bool started;
    bool enabled;
} servo_output_t;

static servo_output_t s_servos[SERVO_COUNT] = {
    {.gpio = BOARD_SERVO_S1_GPIO, .pulse_us = 1500, .target_pulse_us = 1500,
     .position_us = 1500.0f},
    {.gpio = BOARD_SERVO_S2_GPIO, .pulse_us = 1500, .target_pulse_us = 1500,
     .position_us = 1500.0f},
};
static bool s_initialized;
static SemaphoreHandle_t s_servo_mutex;

/* Call only while holding s_servo_mutex. */
static esp_err_t apply_pulse_locked(servo_output_t *output, uint32_t pulse_us)
{
    esp_err_t err = mcpwm_comparator_set_compare_value(output->comparator, pulse_us);
    if (err != ESP_OK) return err;
    err = mcpwm_generator_set_force_level(output->generator, -1, true);
    if (err != ESP_OK) return err;
    if (!output->started) {
        err = mcpwm_timer_start_stop(output->timer, MCPWM_TIMER_START_NO_STOP);
        if (err != ESP_OK) return err;
        output->started = true;
    }
    output->pulse_us = pulse_us;
    output->enabled = true;
    return ESP_OK;
}

static void servo_motion_task(void *argument)
{
    (void)argument;
    TickType_t last_wake = xTaskGetTickCount();
    const float acceleration_us_s2 = SERVO_ACCELERATION_DEG_S2 * SERVO_US_PER_DEG;
    const float max_delta_v = acceleration_us_s2 * SERVO_STEP_S;
    for (;;) {
        vTaskDelayUntil(&last_wake, pdMS_TO_TICKS(SERVO_INTERPOLATION_PERIOD_MS));
        xSemaphoreTake(s_servo_mutex, portMAX_DELAY);
        for (int i = 0; i < SERVO_COUNT; ++i) {
            servo_output_t *output = &s_servos[i];
            if (!output->enabled ||
                (output->position_us == (float)output->target_pulse_us &&
                 output->velocity_us_s == 0.0f)) continue;

            const float remaining = (float)output->target_pulse_us - output->position_us;
            const float braking_speed = sqrtf(2.0f * acceleration_us_s2 * fabsf(remaining));
            const float speed_limit = fminf(output->max_speed_us_s, braking_speed);
            const float desired_velocity = remaining > 0.0f ? speed_limit :
                                           remaining < 0.0f ? -speed_limit : 0.0f;
            const float velocity_change = fmaxf(-max_delta_v,
                fminf(max_delta_v, desired_velocity - output->velocity_us_s));
            float next_velocity = output->velocity_us_s + velocity_change;
            float next_position = output->position_us + next_velocity * SERVO_STEP_S;
            if ((remaining >= 0.0f && next_position >= output->target_pulse_us) ||
                (remaining <= 0.0f && next_position <= output->target_pulse_us)) {
                next_position = (float)output->target_pulse_us;
                next_velocity = 0.0f;
            }
            const uint32_t next_pulse = (uint32_t)(next_position + 0.5f);
            if (next_pulse != output->pulse_us &&
                apply_pulse_locked(output, next_pulse) != ESP_OK) {
                /* Keep the last valid PWM for a loaded linkage. */
                output->target_pulse_us = output->pulse_us;
                output->position_us = (float)output->pulse_us;
                output->velocity_us_s = 0.0f;
                continue;
            }
            output->position_us = next_position;
            output->velocity_us_s = next_velocity;
        }
        xSemaphoreGive(s_servo_mutex);
    }
}

static esp_err_t configure_servo(servo_output_t *servo)
{
    const mcpwm_timer_config_t timer_config = {
        .group_id = SERVO_MCPWM_GROUP,
        .clk_src = MCPWM_TIMER_CLK_SRC_DEFAULT,
        .resolution_hz = SERVO_TIMEBASE_RESOLUTION_HZ,
        .period_ticks = SERVO_TIMEBASE_PERIOD_TICKS,
        .count_mode = MCPWM_TIMER_COUNT_MODE_UP,
    };
    esp_err_t err = mcpwm_new_timer(&timer_config, &servo->timer);
    if (err != ESP_OK) return err;

    const mcpwm_operator_config_t operator_config = {.group_id = SERVO_MCPWM_GROUP};
    err = mcpwm_new_operator(&operator_config, &servo->oper);
    if (err != ESP_OK) return err;
    err = mcpwm_operator_connect_timer(servo->oper, servo->timer);
    if (err != ESP_OK) return err;

    const mcpwm_comparator_config_t comparator_config = {.flags.update_cmp_on_tez = true};
    err = mcpwm_new_comparator(servo->oper, &comparator_config, &servo->comparator);
    if (err != ESP_OK) return err;
    err = mcpwm_comparator_set_compare_value(servo->comparator, servo->pulse_us);
    if (err != ESP_OK) return err;

    const mcpwm_generator_config_t generator_config = {.gen_gpio_num = servo->gpio};
    err = mcpwm_new_generator(servo->oper, &generator_config, &servo->generator);
    if (err != ESP_OK) return err;
    err = mcpwm_generator_set_action_on_timer_event(
        servo->generator,
        MCPWM_GEN_TIMER_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP,
                                     MCPWM_TIMER_EVENT_EMPTY,
                                     MCPWM_GEN_ACTION_HIGH));
    if (err != ESP_OK) return err;
    err = mcpwm_generator_set_action_on_compare_event(
        servo->generator,
        MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP,
                                       servo->comparator,
                                       MCPWM_GEN_ACTION_LOW));
    if (err != ESP_OK) return err;
    err = mcpwm_timer_enable(servo->timer);
    if (err != ESP_OK) return err;
    /* Do not move the servo at boot: hold output low until explicitly commanded. */
    return mcpwm_generator_set_force_level(servo->generator, 0, true);
}

static esp_err_t validate_servo(servo_id_t servo)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    if (servo < 0 || servo >= SERVO_COUNT) return ESP_ERR_INVALID_ARG;
    return ESP_OK;
}

esp_err_t servo_init(void)
{
    if (s_initialized) return ESP_OK;
    s_servo_mutex = xSemaphoreCreateMutex();
    if (s_servo_mutex == NULL) return ESP_ERR_NO_MEM;
    for (int i = 0; i < SERVO_COUNT; ++i) {
        esp_err_t err = configure_servo(&s_servos[i]);
        if (err != ESP_OK) return err;
    }
    s_initialized = true;
    if (xTaskCreate(servo_motion_task, "servo_motion", SERVO_TASK_STACK_BYTES,
                    NULL, SERVO_TASK_PRIORITY, NULL) != pdPASS) {
        s_initialized = false;
        return ESP_ERR_NO_MEM;
    }
    return ESP_OK;
}

esp_err_t servo_set_pulse_us(servo_id_t servo, uint32_t pulse_us)
{
    esp_err_t err = validate_servo(servo);
    if (err != ESP_OK) return err;
    if (pulse_us < SERVO_MIN_PULSE_US || pulse_us > SERVO_MAX_PULSE_US) return ESP_ERR_INVALID_ARG;

    xSemaphoreTake(s_servo_mutex, portMAX_DELAY);
    servo_output_t *output = &s_servos[servo];
    err = apply_pulse_locked(output, pulse_us);
    if (err == ESP_OK) {
        output->target_pulse_us = pulse_us;
        output->position_us = (float)pulse_us;
        output->velocity_us_s = 0.0f;
    }
    xSemaphoreGive(s_servo_mutex);
    return err;
}

esp_err_t servo_set_angle_deg(servo_id_t servo, uint16_t angle_deg)
{
    if (angle_deg > 180) return ESP_ERR_INVALID_ARG;
    const uint32_t pulse_us = SERVO_MIN_PULSE_US +
        (SERVO_MAX_PULSE_US - SERVO_MIN_PULSE_US) * angle_deg / 180U;
    return servo_set_pulse_us(servo, pulse_us);
}

esp_err_t servo_move_smooth_deg(servo_id_t servo, uint16_t angle_deg)
{
    return servo_move_smooth_deg_at_speed(servo, angle_deg, SERVO_DEFAULT_SPEED_DEG_S);
}

esp_err_t servo_move_smooth_deg_at_speed(servo_id_t servo, uint16_t angle_deg,
                                         float speed_deg_s)
{
    esp_err_t err = validate_servo(servo);
    if (err != ESP_OK) return err;
    if (angle_deg > 180 || !isfinite(speed_deg_s) ||
        speed_deg_s < SERVO_MIN_SPEED_DEG_S || speed_deg_s > SERVO_MAX_SPEED_DEG_S) {
        return ESP_ERR_INVALID_ARG;
    }
    const uint32_t target = SERVO_MIN_PULSE_US +
        (SERVO_MAX_PULSE_US - SERVO_MIN_PULSE_US) * angle_deg / 180U;
    xSemaphoreTake(s_servo_mutex, portMAX_DELAY);
    servo_output_t *output = &s_servos[servo];
    if (!output->enabled) err = apply_pulse_locked(output, output->pulse_us);
    if (err == ESP_OK && (output->target_pulse_us != target ||
                          output->max_speed_us_s != speed_deg_s * SERVO_US_PER_DEG)) {
        /* A new goal eases in from the last commanded PWM without jumping. */
        output->position_us = (float)output->pulse_us;
        output->velocity_us_s = 0.0f;
        output->target_pulse_us = target;
        output->max_speed_us_s = speed_deg_s * SERVO_US_PER_DEG;
    }
    xSemaphoreGive(s_servo_mutex);
    return err;
}

esp_err_t servo_get_pulse_us(servo_id_t servo, uint32_t *pulse_us)
{
    esp_err_t err = validate_servo(servo);
    if (err != ESP_OK) return err;
    if (pulse_us == NULL) return ESP_ERR_INVALID_ARG;
    xSemaphoreTake(s_servo_mutex, portMAX_DELAY);
    *pulse_us = s_servos[servo].pulse_us;
    xSemaphoreGive(s_servo_mutex);
    return ESP_OK;
}

esp_err_t servo_get_target_pulse_us(servo_id_t servo, uint32_t *pulse_us)
{
    esp_err_t err = validate_servo(servo);
    if (err != ESP_OK) return err;
    if (pulse_us == NULL) return ESP_ERR_INVALID_ARG;
    xSemaphoreTake(s_servo_mutex, portMAX_DELAY);
    *pulse_us = s_servos[servo].target_pulse_us;
    xSemaphoreGive(s_servo_mutex);
    return ESP_OK;
}

esp_err_t servo_hold_all(void)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    xSemaphoreTake(s_servo_mutex, portMAX_DELAY);
    for (int i = 0; i < SERVO_COUNT; ++i) {
        s_servos[i].target_pulse_us = s_servos[i].pulse_us;
        s_servos[i].position_us = (float)s_servos[i].pulse_us;
        s_servos[i].velocity_us_s = 0.0f;
    }
    xSemaphoreGive(s_servo_mutex);
    return ESP_OK;
}

esp_err_t servo_disable(servo_id_t servo)
{
    esp_err_t err = validate_servo(servo);
    if (err != ESP_OK) return err;
    xSemaphoreTake(s_servo_mutex, portMAX_DELAY);
    servo_output_t *output = &s_servos[servo];
    err = mcpwm_generator_set_force_level(output->generator, 0, true);
    if (err == ESP_OK) {
        output->enabled = false;
        output->target_pulse_us = output->pulse_us;
        output->position_us = (float)output->pulse_us;
        output->velocity_us_s = 0.0f;
    }
    xSemaphoreGive(s_servo_mutex);
    return err;
}

esp_err_t servo_disable_all(void)
{
    esp_err_t first_error = ESP_OK;
    for (int i = 0; i < SERVO_COUNT; ++i) {
        esp_err_t err = servo_disable((servo_id_t)i);
        if (first_error == ESP_OK && err != ESP_OK) first_error = err;
    }
    return first_error;
}

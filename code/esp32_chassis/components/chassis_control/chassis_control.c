#include "chassis_control.h"
#include "action_braking.h"

#include <math.h>
#include <stddef.h>
#include <string.h>

#include "driver/gpio.h"
#include "encoder.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "imu.h"
#include "pwm_motor.h"

#define PI_F 3.14159265358979323846f
#define CONTROL_TASK_STACK 4096
#define CONTROL_TASK_PRIORITY 8
#define SPEED_WINDOW_SAMPLES 4
#define YAW_TOLERANCE_RAD (2.0f * PI_F / 180.0f)
#define GYRO_TURN_TOLERANCE_RAD (1.0f * PI_F / 180.0f)
#define SETTLED_SPEED_MPS 0.012f
#define SETTLED_YAW_RAD_S 0.06f
#define REQUIRED_SETTLED_MS 60U
/* At 100 Hz allow two missed gyro updates at a segment boundary. A short
 * dropout during motion can be bridged without certifying a stale endpoint. */
#define HEADING_BOUNDARY_MAX_AGE_US 30000
#define ACTION_POSITION_GAIN 1.8f
#define ACTION_YAW_GAIN 2.0f
/* A pure Twist carries no correction limit. Match the teleop's default turn speed. */
#define VELOCITY_HOLD_MAX_YAW_RAD_S (30.0f * PI_F / 180.0f)
#define OPPOSITE_FEEDBACK_CUTOFF_MPS 0.04f
#define OVERSPEED_FLOOR_MPS 0.15f
#define OVERSPEED_TARGET_FACTOR 2.0f

static const char *TAG = "chassis_control";
const chassis_pid_gains_t chassis_default_pid_gains = {
    .kp = 1.0f,
    .ki = 0.8f,
    .kd = 0.05f,
};
static const pwm_motor_id_t s_motor_ids[CHASSIS_WHEEL_COUNT] = {
    PWM_MOTOR_M1, PWM_MOTOR_M2, PWM_MOTOR_M3, PWM_MOTOR_M4,
};

typedef enum { MODE_STOP, MODE_VELOCITY, MODE_VELOCITY_BLOCKED, MODE_ACTION, MODE_ESTOP } control_mode_t;

typedef struct {
    float kp, ki, kd;
    float integral;
    float previous_error;
} wheel_pid_t;

static chassis_control_config_t s_config;
static wheel_pid_t s_pid[CHASSIS_WHEEL_COUNT];
static int32_t s_previous_counts[CHASSIS_WHEEL_COUNT];
static chassis_odometry_t s_odometry;
static chassis_wheel_state_t s_wheel_states[CHASSIS_WHEEL_COUNT];
static chassis_action_status_t s_action_status;
static control_mode_t s_mode = MODE_STOP;
static chassis_fault_t s_fault = CHASSIS_FAULT_NONE;
static float s_command_vx, s_command_vy, s_command_wz;
static float s_current_vx, s_current_vy, s_current_wz;
static float s_goal_x, s_goal_y, s_goal_yaw;
static float s_action_max_linear, s_action_max_angular;
static float s_action_yaw_tolerance;
static int64_t s_action_started_us;
static uint32_t s_action_timeout_ms;
static bool s_action_holding_position;
static int s_settled_cycles;
static float s_action_parked_radius;
static int64_t s_action_parked_since_us;
static int64_t s_last_velocity_command_us;
static bool s_imu_enabled;
/* Gyro reference for one relative action or pure-translation velocity burst. */
static struct {
    bool active;
    uint32_t epoch;
    double gyro_start;
    double odom_start;
    uint32_t loss_count;
} s_heading;
static bool s_initialized;
static portMUX_TYPE s_lock = portMUX_INITIALIZER_UNLOCKED;
/* Serialize all post-init PWM writes with emergency stop. Never hold s_lock
 * while waiting for this mutex or while calling an LEDC driver function. */
static SemaphoreHandle_t s_output_mutex;

static float clampf_local(float value, float low, float high)
{
    return value < low ? low : (value > high ? high : value);
}

static float maxf_local(float a, float b) { return a > b ? a : b; }

static void limit_vector(float *x, float *y, float limit)
{
    const float magnitude = hypotf(*x, *y);
    if (magnitude > limit) {
        const float scale = limit / magnitude;
        *x *= scale;
        *y *= scale;
    }
}

static bool finite_nonnegative(float value)
{
    return isfinite(value) && value >= 0.0f;
}

static bool is_translation(float x, float y, float yaw)
{
    return (x != 0.0f || y != 0.0f) && yaw == 0.0f;
}

/* Called under s_lock on command acceptance. A failed request leaves an
 * already-running command's reference intact. The IMU read copies cached
 * values under a separate short lock; it never touches the I2C bus. */
static esp_err_t begin_heading(bool use_gyro)
{
    if (s_imu_enabled && use_gyro) {
        double yaw;
        float rate;
        uint32_t epoch;
        int64_t age_us;
        if (!imu_heading_read_with_age(&yaw, &rate, &epoch, &age_us) ||
            age_us > HEADING_BOUNDARY_MAX_AGE_US) return ESP_ERR_NOT_FOUND;
        s_heading.gyro_start = yaw;
        s_heading.odom_start = s_odometry.yaw_rad;
        s_heading.epoch = epoch;
        s_heading.active = true;
    } else {
        s_heading.active = false;
    }
    return ESP_OK;
}

static bool velocity_expired(int64_t now_us)
{
    return now_us - s_last_velocity_command_us >
           (int64_t)s_config.velocity_command_timeout_ms * 1000;
}

/* A speed change in the same direction is still the same key/velocity burst. */
static bool continues_translation(float vx, float vy, int64_t now_us)
{
    if ((s_mode != MODE_VELOCITY && s_mode != MODE_VELOCITY_BLOCKED) ||
        velocity_expired(now_us) || s_command_wz != 0.0f) return false;
    const float dot = vx * s_command_vx + vy * s_command_vy;
    const float cross = vx * s_command_vy - vy * s_command_vx;
    return dot > 0.0f && fabsf(cross) <= 1.0e-4f * dot;
}

void chassis_control_get_default_config(chassis_control_config_t *config)
{
    if (config == NULL) return;
    memset(config, 0, sizeof(*config));
    config->wheel_diameter_m = 0.065f;
    /* Wheel-center distances from the chassis drawing, in the vehicle frame. */
    config->wheelbase_x_m = 0.174f;
    config->wheelbase_y_m = 0.196f;
    /* Yahboom 310 motor: 13 encoder lines x 4 quadrature edges x 20:1 gearing. */
    config->counts_per_wheel_rev = 1040.0f;
    for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
        config->motor_polarity[i] = 1;
        config->encoder_polarity[i] = 1;
    }
    /* Chassis-forward motion uses input B on the left and A on the right.
     * Input A decreases raw encoder counts, so invert feedback on the right. */
    config->motor_polarity[CHASSIS_WHEEL_FRONT_LEFT] = -1;
    config->motor_polarity[CHASSIS_WHEEL_REAR_LEFT] = -1;
    config->encoder_polarity[CHASSIS_WHEEL_FRONT_RIGHT] = -1;
    config->encoder_polarity[CHASSIS_WHEEL_REAR_RIGHT] = -1;
    config->pid_kp = chassis_default_pid_gains.kp;
    config->pid_ki = chassis_default_pid_gains.ki;
    config->pid_kd = chassis_default_pid_gains.kd;
    /* 60% is the confirmed working single-motor pulse on this chassis.
     * It is a provisional breakaway feedforward, not a tuned running duty. */
    config->minimum_duty = 0.60f;
    config->maximum_duty = 0.85f;
    config->maximum_linear_speed_mps = 1.0f;
    config->maximum_angular_speed_rad_s = 3.14f;
    /* A 45-degree translation with simultaneous yaw gives the largest wheel target. */
    const float yaw_arm_m = 0.5f * (config->wheelbase_x_m + config->wheelbase_y_m);
    config->maximum_wheel_speed_mps = sqrtf(2.0f) * config->maximum_linear_speed_mps
                                    + yaw_arm_m * config->maximum_angular_speed_rad_s;
    config->linear_acceleration_mps2 = 0.35f;
    config->angular_acceleration_rad_s2 = 1.5f;
    config->velocity_command_timeout_ms = 500;
    config->control_period_ms = 5;
}

static esp_err_t validate_config(const chassis_control_config_t *c)
{
    if (c == NULL || !isfinite(c->wheel_diameter_m) || c->wheel_diameter_m <= 0.0f ||
        !isfinite(c->wheelbase_x_m) || c->wheelbase_x_m <= 0.0f ||
        !isfinite(c->wheelbase_y_m) || c->wheelbase_y_m <= 0.0f ||
        !isfinite(c->counts_per_wheel_rev) || c->counts_per_wheel_rev <= 0.0f ||
        !isfinite(c->pid_kp) || c->pid_kp < 0.0f ||
        !isfinite(c->pid_ki) || c->pid_ki < 0.0f ||
        !isfinite(c->pid_kd) || c->pid_kd < 0.0f ||
        !isfinite(c->minimum_duty) || c->minimum_duty < 0.0f || c->minimum_duty >= 1.0f ||
        !isfinite(c->maximum_duty) || c->maximum_duty <= 0.0f || c->maximum_duty > 1.0f ||
        c->minimum_duty > c->maximum_duty ||
        !isfinite(c->maximum_wheel_speed_mps) || c->maximum_wheel_speed_mps <= 0.0f ||
        !isfinite(c->maximum_linear_speed_mps) || c->maximum_linear_speed_mps <= 0.0f ||
        !isfinite(c->maximum_angular_speed_rad_s) || c->maximum_angular_speed_rad_s <= 0.0f ||
        !isfinite(c->linear_acceleration_mps2) || c->linear_acceleration_mps2 <= 0.0f ||
        !isfinite(c->angular_acceleration_rad_s2) || c->angular_acceleration_rad_s2 <= 0.0f ||
        c->velocity_command_timeout_ms == 0 || c->control_period_ms == 0 ||
        pdMS_TO_TICKS(c->control_period_ms) == 0) {
        return ESP_ERR_INVALID_ARG;
    }
    for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
        if ((c->motor_polarity[i] != 1 && c->motor_polarity[i] != -1) ||
            (c->encoder_polarity[i] != 1 && c->encoder_polarity[i] != -1)) {
            return ESP_ERR_INVALID_ARG;
        }
    }
    return ESP_OK;
}

static void mecanum_inverse(float vx, float vy, float wz, float out[CHASSIS_WHEEL_COUNT])
{
    const float k = (s_config.wheelbase_x_m + s_config.wheelbase_y_m) * 0.5f;
    /* Body frame: +Y is left and +yaw is counter-clockwise. */
    out[CHASSIS_WHEEL_FRONT_LEFT] = vx - vy - k * wz;
    out[CHASSIS_WHEEL_REAR_LEFT] = vx + vy - k * wz;
    out[CHASSIS_WHEEL_FRONT_RIGHT] = vx + vy + k * wz;
    out[CHASSIS_WHEEL_REAR_RIGHT] = vx - vy + k * wz;
}

static void mecanum_forward(const float wheel[CHASSIS_WHEEL_COUNT], float *vx, float *vy, float *wz)
{
    const float k = (s_config.wheelbase_x_m + s_config.wheelbase_y_m) * 0.5f;
    const float fl = wheel[CHASSIS_WHEEL_FRONT_LEFT];
    const float rl = wheel[CHASSIS_WHEEL_REAR_LEFT];
    const float fr = wheel[CHASSIS_WHEEL_FRONT_RIGHT];
    const float rr = wheel[CHASSIS_WHEEL_REAR_RIGHT];
    *vx = (fl + rl + fr + rr) * 0.25f;
    *vy = (-fl + rl + fr - rr) * 0.25f;
    *wz = (-fl - rl + fr + rr) / (4.0f * k);
}

static void scale_wheel_targets(float wheel[CHASSIS_WHEEL_COUNT])
{
    float largest = 0.0f;
    for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) largest = maxf_local(largest, fabsf(wheel[i]));
    if (largest > s_config.maximum_wheel_speed_mps) {
        const float scale = s_config.maximum_wheel_speed_mps / largest;
        for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) wheel[i] *= scale;
    }
}

static float slew(float current, float target, float max_delta)
{
    return current + clampf_local(target - current, -max_delta, max_delta);
}

static float pid_duty(int index, float target_mps, float measured_mps, float dt, bool relative_move)
{
    portENTER_CRITICAL(&s_lock);
    wheel_pid_t *pid = &s_pid[index];
    if (fabsf(target_mps) < 0.003f) {
        pid->integral = 0.0f;
        pid->previous_error = 0.0f;
        portEXIT_CRITICAL(&s_lock);
        return 0.0f;
    }

    const float direction = target_mps >= 0.0f ? 1.0f : -1.0f;
    const float measured_along_target = direction * measured_mps;
    const float error = fabsf(target_mps) - measured_along_target;
    /* Wrong feedback polarity previously held all four motors at 85%.
     * Cut drive on significant opposite feedback; this also allows a wheel
     * to coast down before reversing direction. */
    if (measured_along_target < -OPPOSITE_FEEDBACK_CUTOFF_MPS) {
        pid->integral = 0.0f;
        pid->previous_error = 0.0f;
        portEXIT_CRITICAL(&s_lock);
        return 0.0f;
    }
    /* Provisional overspeed guard while the duty curve is tuned. */
    if (measured_along_target > maxf_local(OVERSPEED_FLOOR_MPS,
                                           OVERSPEED_TARGET_FACTOR * fabsf(target_mps))) {
        pid->previous_error = error;
        portEXIT_CRITICAL(&s_lock);
        return 0.0f;
    }
    const float derivative = (error - pid->previous_error) / dt;
    const float candidate_integral = clampf_local(pid->integral + error * dt, -1.0f, 1.0f);
    const float feedforward = relative_move
        ? action_feedforward(s_config.minimum_duty, fabsf(target_mps), measured_along_target)
        : s_config.minimum_duty;
    const float candidate = feedforward + pid->kp * error +
                            pid->ki * candidate_integral + pid->kd * derivative;
    /* The feedforward starts the motor. Negative feedback can reduce duty
     * below it after the encoder reports motion. Never reverse the wheel
     * merely because the measured speed overshot the target. */
    if ((candidate > 0.0f && candidate < s_config.maximum_duty) ||
        (candidate >= s_config.maximum_duty && error < 0.0f) ||
        (candidate <= 0.0f && error > 0.0f)) {
        pid->integral = candidate_integral;
    }
    pid->previous_error = error;
    const float magnitude = clampf_local(feedforward + pid->kp * error +
                                         pid->ki * pid->integral + pid->kd * derivative,
                                         0.0f, s_config.maximum_duty);
    portEXIT_CRITICAL(&s_lock);
    return direction * magnitude;
}

static void pid_reset(void)
{
    portENTER_CRITICAL(&s_lock);
    for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
        s_pid[i].integral = 0.0f;
        s_pid[i].previous_error = 0.0f;
    }
    portEXIT_CRITICAL(&s_lock);
}

static void latch_fault(chassis_fault_t fault)
{
    portENTER_CRITICAL(&s_lock);
    s_mode = MODE_ESTOP;
    s_heading.active = false;
    if (s_fault == CHASSIS_FAULT_NONE) s_fault = fault;
    s_command_vx = s_command_vy = s_command_wz = 0.0f;
    s_current_vx = s_current_vy = s_current_wz = 0.0f;
    s_action_status.state = CHASSIS_ACTION_FAULT;
    for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
        s_wheel_states[i].target_mps = 0.0f;
        s_wheel_states[i].signed_duty = 0.0f;
    }
    portEXIT_CRITICAL(&s_lock);
    pid_reset();
}

static esp_err_t stop_motor_outputs(void)
{
    xSemaphoreTake(s_output_mutex, portMAX_DELAY);
    const esp_err_t err = pwm_motor_stop_all();
    if (err != ESP_OK) latch_fault(CHASSIS_FAULT_MOTOR_OUTPUT);
    xSemaphoreGive(s_output_mutex);
    return err;
}

static esp_err_t write_motor_output(int i, float signed_duty)
{
    if (fabsf(signed_duty) < 0.001f) {
        return pwm_motor_stop(s_motor_ids[i]);
    }
    signed_duty *= (float)s_config.motor_polarity[i];
    const pwm_motor_input_t input = signed_duty >= 0.0f ? PWM_MOTOR_INPUT_A : PWM_MOTOR_INPUT_B;
    const uint16_t permille = (uint16_t)lroundf(fabsf(signed_duty) * 1000.0f);
    return pwm_motor_set_input_duty_permille(s_motor_ids[i], input, permille);
}

static void control_task(void *arg)
{
    (void)arg;
    const TickType_t period_ticks = pdMS_TO_TICKS(s_config.control_period_ms);
    const float dt = (float)s_config.control_period_ms / 1000.0f;
    TickType_t last_wake = xTaskGetTickCount();
    int64_t last_us = esp_timer_get_time();
    int32_t counts[CHASSIS_WHEEL_COUNT];
    int32_t deltas[CHASSIS_WHEEL_COUNT];
    int32_t count_history[SPEED_WINDOW_SAMPLES][CHASSIS_WHEEL_COUNT] = {0};
    float dt_history[SPEED_WINDOW_SAMPLES] = {0};
    unsigned history_next = 0;
    unsigned history_size = 0;
    float instantaneous_wheel[CHASSIS_WHEEL_COUNT];
    float measured_wheel[CHASSIS_WHEEL_COUNT];
    bool encoder_fault_logged = false;
    bool motor_fault_logged = false;

    while (true) {
        vTaskDelayUntil(&last_wake, period_ticks);
        const int64_t now_us = esp_timer_get_time();
        const int64_t interval_us = now_us - last_us;
        float actual_dt = (float)interval_us / 1000000.0f;
        last_us = now_us;
        if (!isfinite(actual_dt) || actual_dt <= 0.0f || actual_dt > 0.1f) actual_dt = dt;

        if (encoder_get_counts(counts) != ESP_OK) {
            latch_fault(CHASSIS_FAULT_ENCODER_READ);
            (void)stop_motor_outputs();
            if (!encoder_fault_logged) {
                ESP_LOGE(TAG, "Encoder read failed; motor outputs stopped, controller latched");
                encoder_fault_logged = true;
            }
            continue;
        }

        const float meters_per_count = (PI_F * s_config.wheel_diameter_m) / s_config.counts_per_wheel_rev;
        dt_history[history_next] = actual_dt;
        for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
            const int32_t delta = counts[i] - s_previous_counts[i];
            s_previous_counts[i] = counts[i];
            deltas[i] = delta;
            count_history[history_next][i] = delta;
            instantaneous_wheel[i] = (float)delta * meters_per_count *
                                     (float)s_config.encoder_polarity[i] / actual_dt;
        }
        history_next = (history_next + 1U) % SPEED_WINDOW_SAMPLES;
        if (history_size < SPEED_WINDOW_SAMPLES) ++history_size;
        float window_dt = 0.0f;
        for (unsigned sample = 0; sample < history_size; ++sample) window_dt += dt_history[sample];
        float fastest_wheel_mps = 0.0f;
        for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
            int32_t window_counts = 0;
            for (unsigned sample = 0; sample < history_size; ++sample) {
                window_counts += count_history[sample][i];
            }
            measured_wheel[i] = (float)window_counts * meters_per_count *
                                (float)s_config.encoder_polarity[i] / window_dt;
            fastest_wheel_mps = fmaxf(fastest_wheel_mps, fabsf(measured_wheel[i]));
        }

        float instant_vx, instant_vy, instant_wz;
        mecanum_forward(instantaneous_wheel, &instant_vx, &instant_vy, &instant_wz);
        float measured_vx, measured_vy, measured_wz;
        mecanum_forward(measured_wheel, &measured_vx, &measured_vy, &measured_wz);

        portENTER_CRITICAL(&s_lock);
        if ((s_mode == MODE_VELOCITY || s_mode == MODE_VELOCITY_BLOCKED) &&
            velocity_expired(now_us)) {
            s_mode = MODE_STOP;
            s_heading.active = false;
            s_command_vx = s_command_vy = s_command_wz = 0.0f;
        }
        const double old_yaw = s_odometry.yaw_rad;
        s_odometry.yaw_rad += (double)instant_wz * actual_dt;
        bool heading_lost = false;
        bool heading_recent_for_arrival = true;
        if (s_heading.active) {
            double yaw;
            float rate;
            uint32_t epoch;
            int64_t age_us;
            if (imu_heading_read_with_age(&yaw, &rate, &epoch, &age_us) && epoch == s_heading.epoch) {
                s_odometry.yaw_rad = s_heading.odom_start + (yaw - s_heading.gyro_start);
                measured_wz = rate;
                heading_recent_for_arrival = age_us <= HEADING_BOUNDARY_MAX_AGE_US;
            } else {
                /* A new epoch has an unrelated gyro origin. Stop this motion
                 * and require a new segment before taking a fresh reference. */
                s_heading.active = false;
                heading_lost = true;
                ++s_heading.loss_count;
                if (s_mode == MODE_ACTION) {
                    s_action_status.state = CHASSIS_ACTION_FAULT;
                    s_mode = MODE_STOP;
                } else {
                    s_mode = MODE_VELOCITY_BLOCKED;
                }
            }
        }
        const float travel_yaw = (float)(0.5 * (old_yaw + s_odometry.yaw_rad));
        s_odometry.x_m += (instant_vx * cosf(travel_yaw) - instant_vy * sinf(travel_yaw)) * actual_dt;
        s_odometry.y_m += (instant_vx * sinf(travel_yaw) + instant_vy * cosf(travel_yaw)) * actual_dt;
        s_odometry.vx_mps = measured_vx;
        s_odometry.vy_mps = measured_vy;
        s_odometry.wz_rad_s = measured_wz;

        control_mode_t mode = s_mode;
        float requested_vx = 0.0f, requested_vy = 0.0f, requested_wz = 0.0f;
        if (mode == MODE_VELOCITY) {
            requested_vx = s_command_vx;
            requested_vy = s_command_vy;
            requested_wz = s_command_wz;
            if (s_heading.active) {
                const float dyaw = (float)(s_heading.odom_start - s_odometry.yaw_rad);
                const float limit = fminf(VELOCITY_HOLD_MAX_YAW_RAD_S, s_config.maximum_angular_speed_rad_s);
                requested_wz = clampf_local(ACTION_YAW_GAIN * dyaw, -limit, limit);
            }
        } else if (mode == MODE_ACTION) {
            const double dx_world = s_goal_x - s_odometry.x_m;
            const double dy_world = s_goal_y - s_odometry.y_m;
            float dyaw = (float)(s_goal_yaw - s_odometry.yaw_rad);
            const float yaw = (float)s_odometry.yaw_rad;
            const float dx_body = (float)dx_world * cosf(yaw) + (float)dy_world * sinf(yaw);
            const float dy_body = -(float)dx_world * sinf(yaw) + (float)dy_world * cosf(yaw);
            const float remaining = hypotf(dx_body, dy_body);
            /* Constant deceleration gives a stopping displacement of
             * velocity_vector * speed / (2*a). Work in the current body frame
             * throughout, including a relative goal that translates and turns. */
            const float brake_factor = hypotf(measured_vx, measured_vy) /
                                       (2.0f * s_config.linear_acceleration_mps2);
            requested_vx = action_approach_speed(dx_body, measured_vx, brake_factor, ACTION_POSITION_GAIN);
            requested_vy = action_approach_speed(dy_body, measured_vy, brake_factor, ACTION_POSITION_GAIN);
            limit_vector(&requested_vx, &requested_vy, s_action_max_linear);
            requested_wz = clampf_local(ACTION_YAW_GAIN * dyaw,
                                         -s_action_max_angular, s_action_max_angular);
            s_action_status.remaining_x_m = (float)dx_world;
            s_action_status.remaining_y_m = (float)dy_world;
            s_action_status.remaining_yaw_rad = dyaw;
            s_action_holding_position = action_hold_position(s_action_holding_position, remaining);
            const bool heading_ok = fabsf(dyaw) <= s_action_yaw_tolerance;
            const bool within_goal = s_action_holding_position && heading_ok;
            if (s_action_holding_position) requested_vx = requested_vy = 0.0f;
            if (within_goal) requested_wz = 0.0f;
            const bool stopped = heading_recent_for_arrival &&
                hypotf(measured_vx, measured_vy) <= SETTLED_SPEED_MPS &&
                fabsf(measured_wz) <= SETTLED_YAW_RAD_S;
            if (within_goal && stopped) {
                ++s_settled_cycles;
            } else {
                s_settled_cycles = 0;
            }
            const bool parked = action_parked_at_goal(remaining, s_action_parked_radius,
                stopped && heading_ok && fastest_wheel_mps <= SETTLED_SPEED_MPS,
                interval_us <= (int64_t)s_config.control_period_ms * 2000, now_us, &s_action_parked_since_us);
            if (parked || s_settled_cycles >=
                    (int)((REQUIRED_SETTLED_MS + s_config.control_period_ms - 1U) / s_config.control_period_ms)) {
                if (parked) {
                    /* These wheels are already stopped. Drop the residual drive
                     * demand before announcing success and accepting the next goal. */
                    s_current_vx = s_current_vy = s_current_wz = 0.0f;
                }
                s_action_status.state = CHASSIS_ACTION_SUCCEEDED;
                s_mode = MODE_STOP;
                s_heading.active = false;
                mode = MODE_STOP;
                requested_vx = requested_vy = requested_wz = 0.0f;
            }
            if (mode == MODE_ACTION && s_action_timeout_ms > 0 &&
                now_us - s_action_started_us > (int64_t)s_action_timeout_ms * 1000) {
                s_action_status.state = CHASSIS_ACTION_TIMED_OUT;
                s_mode = MODE_STOP;
                s_heading.active = false;
                mode = MODE_STOP;
                requested_vx = requested_vy = requested_wz = 0.0f;
            }
        }
        portEXIT_CRITICAL(&s_lock);
        if (heading_lost) ESP_LOGW(TAG, "IMU heading lost; stopping motion");

        if (mode == MODE_ESTOP) {
            (void)stop_motor_outputs();
            portENTER_CRITICAL(&s_lock);
            s_current_vx = s_current_vy = s_current_wz = 0.0f;
            for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
                s_wheel_states[i].target_mps = 0.0f;
                s_wheel_states[i].measured_mps = measured_wheel[i];
                s_wheel_states[i].signed_duty = 0.0f;
                s_wheel_states[i].encoder_count = counts[i];
                s_wheel_states[i].encoder_delta = deltas[i];
            }
            portEXIT_CRITICAL(&s_lock);
            pid_reset();
            continue;
        }

        const float max_linear_delta = s_config.linear_acceleration_mps2 * actual_dt;
        const float max_angular_delta = s_config.angular_acceleration_rad_s2 * actual_dt;
        portENTER_CRITICAL(&s_lock);
        const float current_vx = s_current_vx;
        const float current_vy = s_current_vy;
        const float current_wz = s_current_wz;
        portEXIT_CRITICAL(&s_lock);
        float delta_vx = requested_vx - current_vx;
        float delta_vy = requested_vy - current_vy;
        limit_vector(&delta_vx, &delta_vy, max_linear_delta);
        float next_vx = current_vx + delta_vx;
        float next_vy = current_vy + delta_vy;
        float next_wz = slew(current_wz, requested_wz, max_angular_delta);
        portENTER_CRITICAL(&s_lock);
        if (s_mode == MODE_ESTOP) next_vx = next_vy = next_wz = 0.0f;
        s_current_vx = next_vx;
        s_current_vy = next_vy;
        s_current_wz = next_wz;
        portEXIT_CRITICAL(&s_lock);

        float target_wheel[CHASSIS_WHEEL_COUNT];
        mecanum_inverse(next_vx, next_vy, next_wz, target_wheel);
        scale_wheel_targets(target_wheel);
        float duties[CHASSIS_WHEEL_COUNT] = {0};
        for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
            duties[i] = pid_duty(i, target_wheel[i], measured_wheel[i], actual_dt, mode == MODE_ACTION);
        }

        esp_err_t motor_err = ESP_OK;
        bool estop_active = false;
        xSemaphoreTake(s_output_mutex, portMAX_DELAY);
        for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
            portENTER_CRITICAL(&s_lock);
            estop_active = s_mode == MODE_ESTOP;
            portEXIT_CRITICAL(&s_lock);
            if (estop_active) break;
            motor_err = write_motor_output(i, duties[i]);
            if (motor_err != ESP_OK) break;
        }
        if (motor_err != ESP_OK) {
            latch_fault(CHASSIS_FAULT_MOTOR_OUTPUT);
            (void)pwm_motor_stop_all();
        } else if (estop_active) {
            motor_err = pwm_motor_stop_all();
            if (motor_err != ESP_OK) latch_fault(CHASSIS_FAULT_MOTOR_OUTPUT);
        }
        xSemaphoreGive(s_output_mutex);
        if (motor_err != ESP_OK) {
            if (!motor_fault_logged) {
                ESP_LOGE(TAG, "Motor PWM write failed: %s; controller latched",
                         esp_err_to_name(motor_err));
                motor_fault_logged = true;
            }
            continue;
        }
        if (estop_active) {
            pid_reset();
            continue;
        }
        portENTER_CRITICAL(&s_lock);
        if (s_mode != MODE_ESTOP) {
            for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
                s_wheel_states[i].target_mps = target_wheel[i];
                s_wheel_states[i].measured_mps = measured_wheel[i];
                s_wheel_states[i].signed_duty = duties[i];
                s_wheel_states[i].encoder_count = counts[i];
                s_wheel_states[i].encoder_delta = deltas[i];
            }
        }
        portEXIT_CRITICAL(&s_lock);
    }
}

esp_err_t chassis_control_init(const chassis_control_config_t *config)
{
    if (s_initialized) return ESP_OK;
    chassis_control_config_t defaults;
    if (config == NULL) {
        chassis_control_get_default_config(&defaults);
        config = &defaults;
    }
    esp_err_t err = validate_config(config);
    if (err != ESP_OK) return err;
    s_config = *config;
    for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
        s_pid[i].kp = s_config.pid_kp;
        s_pid[i].ki = s_config.pid_ki;
        s_pid[i].kd = s_config.pid_kd;
    }
    if ((err = pwm_motor_init()) != ESP_OK) return err;
    if ((err = encoder_init()) != ESP_OK) {
        (void)pwm_motor_stop_all();
        return err;
    }
    if ((err = encoder_get_counts(s_previous_counts)) != ESP_OK) {
        (void)pwm_motor_stop_all();
        return err;
    }
    memset(&s_odometry, 0, sizeof(s_odometry));
    memset(s_wheel_states, 0, sizeof(s_wheel_states));
    memset(&s_action_status, 0, sizeof(s_action_status));
    s_action_status.state = CHASSIS_ACTION_IDLE;
    s_fault = CHASSIS_FAULT_NONE;
    s_last_velocity_command_us = esp_timer_get_time();
    s_output_mutex = xSemaphoreCreateMutex();
    if (s_output_mutex == NULL) {
        (void)pwm_motor_stop_all();
        return ESP_ERR_NO_MEM;
    }
    if (xTaskCreate(control_task, "chassis_ctrl", CONTROL_TASK_STACK, NULL,
                    CONTROL_TASK_PRIORITY, NULL) != pdPASS) {
        (void)pwm_motor_stop_all();
        vSemaphoreDelete(s_output_mutex);
        s_output_mutex = NULL;
        return ESP_ERR_NO_MEM;
    }
    s_initialized = true;
    ESP_LOGI(TAG, "Ready: wheel=%.1f mm, wheelbase=%.1f mm, track=%.1f mm, CPR=%.0f, breakaway=%.0f%%, control=%lu Hz",
             s_config.wheel_diameter_m * 1000.0f, s_config.wheelbase_x_m * 1000.0f,
             s_config.wheelbase_y_m * 1000.0f, s_config.counts_per_wheel_rev,
             s_config.minimum_duty * 100.0f, (unsigned long)(1000U / s_config.control_period_ms));
    ESP_LOGI(TAG, "Wheel PID: kp=%.3f ki=%.3f kd=%.3f duty=%.0f..%.0f%%; task priority=%d",
             s_config.pid_kp, s_config.pid_ki, s_config.pid_kd,
             s_config.minimum_duty * 100.0f, s_config.maximum_duty * 100.0f,
             CONTROL_TASK_PRIORITY);
    ESP_LOGI(TAG, "M1-M4 motor signs=[%d,%d,%d,%d] encoder signs=[%d,%d,%d,%d]",
             s_config.motor_polarity[0], s_config.motor_polarity[1],
             s_config.motor_polarity[2], s_config.motor_polarity[3],
             s_config.encoder_polarity[0], s_config.encoder_polarity[1],
             s_config.encoder_polarity[2], s_config.encoder_polarity[3]);
    return ESP_OK;
}

static esp_err_t ensure_initialized(void) { return s_initialized ? ESP_OK : ESP_ERR_INVALID_STATE; }

esp_err_t chassis_set_imu_correction(bool enabled)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    portENTER_CRITICAL(&s_lock);
    if (enabled) {
        const bool moving = s_mode == MODE_ACTION || (s_mode == MODE_VELOCITY &&
            (s_command_vx != 0.0f || s_command_vy != 0.0f || s_command_wz != 0.0f));
        if (!s_imu_enabled && moving) {
            portEXIT_CRITICAL(&s_lock);
            return ESP_ERR_INVALID_STATE;
        }
        double yaw;
        float rate;
        uint32_t epoch;
        if (!imu_heading_read(&yaw, &rate, &epoch)) {
            portEXIT_CRITICAL(&s_lock);
            return ESP_ERR_NOT_FOUND;
        }
    }
    s_imu_enabled = enabled;
    if (!enabled) {
        s_heading.active = false;
        if (s_mode == MODE_VELOCITY_BLOCKED) s_mode = MODE_STOP;
    }
    portEXIT_CRITICAL(&s_lock);
    return ESP_OK;
}

void chassis_get_heading_status(chassis_heading_status_t *status)
{
    if (status == NULL) return;
    portENTER_CRITICAL(&s_lock);
    status->enabled = s_imu_enabled;
    status->active = s_heading.active;
    status->deviation_rad = s_heading.active ? (float)(s_odometry.yaw_rad - s_heading.odom_start) : 0.0f;
    status->correction_rad_s = s_heading.active ? s_current_wz : 0.0f;
    status->loss_count = s_heading.loss_count;
    portEXIT_CRITICAL(&s_lock);
}

esp_err_t chassis_set_velocity(float vx_mps, float vy_mps, float wz_rad_s)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    if (!isfinite(vx_mps) || !isfinite(vy_mps) || !isfinite(wz_rad_s)) return ESP_ERR_INVALID_ARG;
    limit_vector(&vx_mps, &vy_mps, s_config.maximum_linear_speed_mps);
    wz_rad_s = clampf_local(wz_rad_s, -s_config.maximum_angular_speed_rad_s,
                            s_config.maximum_angular_speed_rad_s);
    portENTER_CRITICAL(&s_lock);
    if (s_mode == MODE_ESTOP || s_mode == MODE_ACTION) {
        portEXIT_CRITICAL(&s_lock);
        return ESP_ERR_INVALID_STATE;
    }
    const int64_t now_us = esp_timer_get_time();
    esp_err_t err = ESP_OK;
    const bool translation = is_translation(vx_mps, vy_mps, wz_rad_s);
    if (s_imu_enabled && translation && continues_translation(vx_mps, vy_mps, now_us)) {
        /* Replayed or refreshed packets may renew a lease, never re-zero yaw
         * or resume a burst that lost its IMU reference. */
        if (s_mode == MODE_VELOCITY_BLOCKED) err = ESP_ERR_NOT_FOUND;
    } else {
        err = begin_heading(translation);
    }
    if (err != ESP_OK) s_heading.active = false;
    s_mode = err == ESP_OK ? MODE_VELOCITY : MODE_VELOCITY_BLOCKED;
    s_command_vx = vx_mps;
    s_command_vy = vy_mps;
    s_command_wz = wz_rad_s;
    s_last_velocity_command_us = now_us;
    portEXIT_CRITICAL(&s_lock);
    return err;
}

esp_err_t chassis_move_relative(float dx_m, float dy_m, float dyaw_rad,
                                float max_linear_speed_mps,
                                float max_angular_speed_rad_s,
                                uint32_t timeout_ms)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    if (!isfinite(dx_m) || !isfinite(dy_m) || !isfinite(dyaw_rad) ||
        !isfinite(max_linear_speed_mps) || max_linear_speed_mps <= 0.0f ||
        !isfinite(max_angular_speed_rad_s) || max_angular_speed_rad_s <= 0.0f || timeout_ms == 0) {
        return ESP_ERR_INVALID_ARG;
    }
    max_linear_speed_mps = fminf(max_linear_speed_mps, s_config.maximum_linear_speed_mps);
    max_angular_speed_rad_s = fminf(max_angular_speed_rad_s, s_config.maximum_angular_speed_rad_s);
    portENTER_CRITICAL(&s_lock);
    if (s_mode == MODE_ESTOP || s_action_status.state == CHASSIS_ACTION_RUNNING) {
        portEXIT_CRITICAL(&s_lock);
        return ESP_ERR_INVALID_STATE;
    }
    /* Wheel yaw can advance ahead of the body on a slipping turn. Use the
     * same gyro delta for steering and for projecting encoder travel. */
    esp_err_t err = begin_heading(dx_m != 0.0f || dy_m != 0.0f || dyaw_rad != 0.0f);
    if (err != ESP_OK) {
        portEXIT_CRITICAL(&s_lock);
        return err;
    }
    const double x0 = s_odometry.x_m, y0 = s_odometry.y_m, yaw0 = s_odometry.yaw_rad;
    s_goal_x = x0 + dx_m * cos(yaw0) - dy_m * sin(yaw0);
    s_goal_y = y0 + dx_m * sin(yaw0) + dy_m * cos(yaw0);
    s_goal_yaw = yaw0 + dyaw_rad;
    s_action_max_linear = max_linear_speed_mps;
    s_action_max_angular = max_angular_speed_rad_s;
    s_action_yaw_tolerance = s_heading.active && dyaw_rad != 0.0f ? GYRO_TURN_TOLERANCE_RAD : YAW_TOLERANCE_RAD;
    s_action_timeout_ms = timeout_ms;
    s_action_started_us = esp_timer_get_time();
    /* A rotation or a goal already inside the accepted radius starts parked. */
    s_action_holding_position = action_hold_position(true, hypotf(dx_m, dy_m));
    s_settled_cycles = 0;
    s_action_parked_radius = action_parked_radius(dx_m, dy_m, dyaw_rad);
    s_action_parked_since_us = 0;
    s_action_status.state = CHASSIS_ACTION_RUNNING;
    s_action_status.remaining_x_m = dx_m;
    s_action_status.remaining_y_m = dy_m;
    s_action_status.remaining_yaw_rad = dyaw_rad;
    s_mode = MODE_ACTION;
    portEXIT_CRITICAL(&s_lock);
    return ESP_OK;
}

static bool finite_nonnegative_pair(float distance, float speed)
{
    return finite_nonnegative(distance) && isfinite(speed) && speed > 0.0f;
}

esp_err_t chassis_forward_cm(float d, float v, uint32_t t)
{ return finite_nonnegative_pair(d, v) ? chassis_move_relative(d / 100.0f, 0, 0, v / 100.0f, 0.1f, t) : ESP_ERR_INVALID_ARG; }
esp_err_t chassis_backward_cm(float d, float v, uint32_t t)
{ return finite_nonnegative_pair(d, v) ? chassis_move_relative(-d / 100.0f, 0, 0, v / 100.0f, 0.1f, t) : ESP_ERR_INVALID_ARG; }
esp_err_t chassis_strafe_left_cm(float d, float v, uint32_t t)
{ return finite_nonnegative_pair(d, v) ? chassis_move_relative(0, d / 100.0f, 0, v / 100.0f, 0.1f, t) : ESP_ERR_INVALID_ARG; }
esp_err_t chassis_strafe_right_cm(float d, float v, uint32_t t)
{ return finite_nonnegative_pair(d, v) ? chassis_move_relative(0, -d / 100.0f, 0, v / 100.0f, 0.1f, t) : ESP_ERR_INVALID_ARG; }
esp_err_t chassis_rotate_deg(float a, float v, uint32_t t)
{ return (isfinite(a) && isfinite(v) && v > 0.0f) ? chassis_move_relative(0, 0, a * PI_F / 180.0f, 0.1f, v * PI_F / 180.0f, t) : ESP_ERR_INVALID_ARG; }

esp_err_t chassis_get_odometry(chassis_odometry_t *odometry)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    if (odometry == NULL) return ESP_ERR_INVALID_ARG;
    portENTER_CRITICAL(&s_lock);
    *odometry = s_odometry;
    portEXIT_CRITICAL(&s_lock);
    return ESP_OK;
}

esp_err_t chassis_get_wheel_states(chassis_wheel_state_t states[CHASSIS_WHEEL_COUNT])
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    if (states == NULL) return ESP_ERR_INVALID_ARG;
    portENTER_CRITICAL(&s_lock);
    memcpy(states, s_wheel_states, sizeof(s_wheel_states));
    portEXIT_CRITICAL(&s_lock);
    return ESP_OK;
}

esp_err_t chassis_get_action_status(chassis_action_status_t *status)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    if (status == NULL) return ESP_ERR_INVALID_ARG;
    portENTER_CRITICAL(&s_lock);
    *status = s_action_status;
    portEXIT_CRITICAL(&s_lock);
    return ESP_OK;
}

esp_err_t chassis_get_safety_status(chassis_safety_status_t *status)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    if (status == NULL) return ESP_ERR_INVALID_ARG;
    portENTER_CRITICAL(&s_lock);
    status->emergency_stopped = s_mode == MODE_ESTOP;
    status->fault = s_fault;
    portEXIT_CRITICAL(&s_lock);
    return ESP_OK;
}

esp_err_t chassis_reset_odometry(void)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    portENTER_CRITICAL(&s_lock);
    if (s_mode == MODE_ACTION) {
        portEXIT_CRITICAL(&s_lock);
        return ESP_ERR_INVALID_STATE;
    }
    if (s_heading.active) s_heading.odom_start -= s_odometry.yaw_rad;
    memset(&s_odometry, 0, sizeof(s_odometry));
    portEXIT_CRITICAL(&s_lock);
    return ESP_OK;
}

esp_err_t chassis_cancel_action(void)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    portENTER_CRITICAL(&s_lock);
    if (s_mode == MODE_ACTION) {
        s_mode = MODE_STOP;
        s_heading.active = false;
        s_action_status.state = CHASSIS_ACTION_CANCELLED;
    }
    portEXIT_CRITICAL(&s_lock);
    return ESP_OK;
}

esp_err_t chassis_stop(void)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    portENTER_CRITICAL(&s_lock);
    if (s_mode == MODE_ESTOP) {
        portEXIT_CRITICAL(&s_lock);
        return ESP_ERR_INVALID_STATE;
    }
    if (s_mode == MODE_ACTION) s_action_status.state = CHASSIS_ACTION_CANCELLED;
    s_mode = MODE_STOP;
    s_heading.active = false;
    s_command_vx = s_command_vy = s_command_wz = 0.0f;
    portEXIT_CRITICAL(&s_lock);
    return ESP_OK;
}

esp_err_t chassis_emergency_stop(void)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    xSemaphoreTake(s_output_mutex, portMAX_DELAY);
    portENTER_CRITICAL(&s_lock);
    if (s_fault == CHASSIS_FAULT_NONE && s_mode == MODE_ACTION) {
        s_action_status.state = CHASSIS_ACTION_CANCELLED;
    }
    s_mode = MODE_ESTOP;
    s_heading.active = false;
    s_command_vx = s_command_vy = s_command_wz = 0.0f;
    s_current_vx = s_current_vy = s_current_wz = 0.0f;
    for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
        s_wheel_states[i].target_mps = 0.0f;
        s_wheel_states[i].signed_duty = 0.0f;
    }
    for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
        s_pid[i].integral = 0.0f;
        s_pid[i].previous_error = 0.0f;
    }
    portEXIT_CRITICAL(&s_lock);
    const esp_err_t err = pwm_motor_stop_all();
    if (err != ESP_OK) {
        latch_fault(CHASSIS_FAULT_MOTOR_OUTPUT);
    }
    xSemaphoreGive(s_output_mutex);
    return err;
}

esp_err_t chassis_clear_emergency_stop(void)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    xSemaphoreTake(s_output_mutex, portMAX_DELAY);
    portENTER_CRITICAL(&s_lock);
    if (s_fault != CHASSIS_FAULT_NONE) {
        portEXIT_CRITICAL(&s_lock);
        xSemaphoreGive(s_output_mutex);
        return ESP_ERR_INVALID_STATE;
    }
    if (s_mode == MODE_ESTOP) {
        s_mode = MODE_STOP;
    }
    portEXIT_CRITICAL(&s_lock);
    xSemaphoreGive(s_output_mutex);
    return ESP_OK;
}

esp_err_t chassis_set_pid_gains(float kp, float ki, float kd)
{
    if (ensure_initialized() != ESP_OK) return ESP_ERR_INVALID_STATE;
    if (!isfinite(kp) || kp < 0.0f || !isfinite(ki) || ki < 0.0f || !isfinite(kd) || kd < 0.0f) {
        return ESP_ERR_INVALID_ARG;
    }
    portENTER_CRITICAL(&s_lock);
    s_config.pid_kp = kp;
    s_config.pid_ki = ki;
    s_config.pid_kd = kd;
    for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
        s_pid[i].kp = kp;
        s_pid[i].ki = ki;
        s_pid[i].kd = kd;
        s_pid[i].integral = 0.0f;
        s_pid[i].previous_error = 0.0f;
    }
    portEXIT_CRITICAL(&s_lock);
    return ESP_OK;
}

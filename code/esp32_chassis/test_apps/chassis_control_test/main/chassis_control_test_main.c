#include <math.h>
#include <stdio.h>

#include "chassis_control.h"
#include "esp_err.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"

#define TELEOP_PERIOD_MS 20U
#define KEY_REPEAT_TIMEOUT_MS 700U
#define ACTION_REPEAT_GAP_MS 700U
#define ACTION_TIMEOUT_MARGIN_MS 8000U
#define LINEAR_SPEED_MIN_CM_S 0.0f
#define LINEAR_SPEED_MAX_CM_S 100.0f
#define LINEAR_SPEED_STEP_CM_S 1.0f
#define LINEAR_SPEED_INITIAL_CM_S 8.0f
#define ANGULAR_SPEED_MIN_DEG_S 0.0f
#define ANGULAR_SPEED_MAX_DEG_S 180.0f
#define ANGULAR_SPEED_STEP_DEG_S 10.0f
#define ANGULAR_SPEED_INITIAL_DEG_S 30.0f

static const char *TAG = "chassis_teleop";

typedef enum {
    DRIVE_NONE = 0,
    DRIVE_FORWARD,
    DRIVE_BACKWARD,
    DRIVE_TURN_LEFT,
    DRIVE_TURN_RIGHT,
    DRIVE_STRAFE_LEFT,
    DRIVE_STRAFE_RIGHT,
} drive_key_t;

static portMUX_TYPE s_input_lock = portMUX_INITIALIZER_UNLOCKED;
static drive_key_t s_latest_drive_key = DRIVE_NONE;
static float s_linear_speed_cm_s = LINEAR_SPEED_INITIAL_CM_S;
static float s_angular_speed_deg_s = ANGULAR_SPEED_INITIAL_DEG_S;
static int64_t s_last_movement_key_us;
static bool s_estop_latched;
static bool s_action_active;
static char s_active_action_key;
static char s_last_action_key;
static int64_t s_last_action_key_us;
static int64_t s_last_ignored_drive_log_us;
static SemaphoreHandle_t s_command_mutex;

static const char *drive_name(drive_key_t key)
{
    switch (key) {
    case DRIVE_FORWARD: return "w forward";
    case DRIVE_BACKWARD: return "s backward";
    case DRIVE_TURN_LEFT: return "a turn-left";
    case DRIVE_TURN_RIGHT: return "d turn-right";
    case DRIVE_STRAFE_LEFT: return "q strafe-left";
    case DRIVE_STRAFE_RIGHT: return "e strafe-right";
    default: return "idle";
    }
}

static float clamp_speed(float value, float low, float high)
{
    return fminf(high, fmaxf(low, value));
}

static void set_drive_key(drive_key_t key)
{
    const int64_t now_us = esp_timer_get_time();
    portENTER_CRITICAL(&s_input_lock);
    const bool changed = s_latest_drive_key != key;
    const bool estop = s_estop_latched;
    const bool action_active = s_action_active;
    const bool log_ignored = (estop || action_active) &&
                             now_us - s_last_ignored_drive_log_us >= 1000000;
    if (log_ignored) s_last_ignored_drive_log_us = now_us;
    if (!action_active && !estop) {
        s_latest_drive_key = key;
        s_last_movement_key_us = now_us;
    }
    portEXIT_CRITICAL(&s_input_lock);
    if ((!estop && !action_active && changed) || log_ignored) {
        ESP_LOGI(TAG, "RX %s%s", drive_name(key),
                 estop ? " (ignored: estop latched)" :
                 action_active ? " (ignored: relative action running)" : "");
    }
}

static const char *action_state_name(chassis_action_state_t state)
{
    switch (state) {
    case CHASSIS_ACTION_IDLE: return "idle";
    case CHASSIS_ACTION_RUNNING: return "running";
    case CHASSIS_ACTION_SUCCEEDED: return "succeeded";
    case CHASSIS_ACTION_CANCELLED: return "cancelled";
    case CHASSIS_ACTION_TIMED_OUT: return "timed-out";
    case CHASSIS_ACTION_FAULT: return "fault";
    default: return "unknown";
    }
}

static const char *fault_name(chassis_fault_t fault)
{
    switch (fault) {
    case CHASSIS_FAULT_NONE: return "none";
    case CHASSIS_FAULT_ENCODER_READ: return "encoder-read";
    case CHASSIS_FAULT_MOTOR_OUTPUT: return "motor-output";
    default: return "unknown";
    }
}

static void teleop_task(void *arg)
{
    (void)arg;
    bool drive_was_active = false;
    while (true) {
        xSemaphoreTake(s_command_mutex, portMAX_DELAY);
        const int64_t now_us = esp_timer_get_time();
        drive_key_t key;
        float linear_speed, angular_speed_deg_s;
        bool estop, action_active;
        bool timed_out = false;

        portENTER_CRITICAL(&s_input_lock);
        key = s_latest_drive_key;
        linear_speed = s_linear_speed_cm_s / 100.0f;
        angular_speed_deg_s = s_angular_speed_deg_s;
        estop = s_estop_latched;
        action_active = s_action_active;
        if (key != DRIVE_NONE && (uint64_t)(now_us - s_last_movement_key_us) >
            (uint64_t)KEY_REPEAT_TIMEOUT_MS * 1000ULL) {
            key = DRIVE_NONE;
            s_latest_drive_key = DRIVE_NONE;
            timed_out = true;
        }
        portEXIT_CRITICAL(&s_input_lock);
        if (timed_out) ESP_LOGW(TAG, "Movement key expired after %u ms; stopping", KEY_REPEAT_TIMEOUT_MS);

        if (action_active) {
            chassis_action_status_t status;
            if (chassis_get_action_status(&status) == ESP_OK &&
                status.state != CHASSIS_ACTION_RUNNING) {
                portENTER_CRITICAL(&s_input_lock);
                s_action_active = false;
                const char action_key = s_active_action_key;
                portEXIT_CRITICAL(&s_input_lock);
                ESP_LOGW(TAG, "Action %c %s; remaining=(%+.1f, %+.1f cm, %+.1f deg)",
                         action_key, action_state_name(status.state),
                         status.remaining_x_m * 100.0f, status.remaining_y_m * 100.0f,
                         status.remaining_yaw_rad * 180.0f / 3.14159265f);
            }
            drive_was_active = false;
        } else if (!estop && key != DRIVE_NONE) {
            float vx = 0.0f, vy = 0.0f, wz = 0.0f;
            const float angular_speed_rad_s = angular_speed_deg_s * 3.14159265f / 180.0f;
            switch (key) {
            case DRIVE_FORWARD:     vx = linear_speed; break;
            case DRIVE_BACKWARD:    vx = -linear_speed; break;
            case DRIVE_TURN_LEFT:   wz = angular_speed_rad_s; break;
            case DRIVE_TURN_RIGHT:  wz = -angular_speed_rad_s; break;
            case DRIVE_STRAFE_LEFT: vy = linear_speed; break;
            case DRIVE_STRAFE_RIGHT:vy = -linear_speed; break;
            case DRIVE_NONE:
            default: break;
            }
            const esp_err_t err = chassis_set_velocity(vx, vy, wz);
            if (err == ESP_ERR_INVALID_STATE) {
                portENTER_CRITICAL(&s_input_lock);
                s_estop_latched = true;
                s_latest_drive_key = DRIVE_NONE;
                portEXIT_CRITICAL(&s_input_lock);
                chassis_safety_status_t safety;
                if (chassis_get_safety_status(&safety) == ESP_OK &&
                    safety.fault != CHASSIS_FAULT_NONE) {
                    ESP_LOGE(TAG, "Controller fault %s latched; inspect hardware and reboot",
                             fault_name(safety.fault));
                } else {
                    ESP_LOGE(TAG, "Controller rejected velocity; check action/estop state");
                }
            } else if (err != ESP_OK) {
                ESP_LOGE(TAG, "Velocity update failed: %s", esp_err_to_name(err));
                (void)chassis_stop();
            } else {
                drive_was_active = true;
            }
        } else if (estop) {
            drive_was_active = false;
        } else if (drive_was_active) {
            (void)chassis_stop();
            drive_was_active = false;
        }
        xSemaphoreGive(s_command_mutex);
        vTaskDelay(pdMS_TO_TICKS(TELEOP_PERIOD_MS));
    }
}

static void status_task(void *arg)
{
    (void)arg;
    while (true) {
        chassis_odometry_t odom;
        chassis_wheel_state_t wheels[CHASSIS_WHEEL_COUNT];
        chassis_action_status_t action;
        chassis_safety_status_t safety;
        if (chassis_get_odometry(&odom) == ESP_OK &&
            chassis_get_wheel_states(wheels) == ESP_OK &&
            chassis_get_action_status(&action) == ESP_OK &&
            chassis_get_safety_status(&safety) == ESP_OK) {
            float linear_cm_s, angular_deg_s;
            drive_key_t key;
            int64_t key_age_ms;
            portENTER_CRITICAL(&s_input_lock);
            linear_cm_s = s_linear_speed_cm_s;
            angular_deg_s = s_angular_speed_deg_s;
            key = s_latest_drive_key;
            key_age_ms = (esp_timer_get_time() - s_last_movement_key_us) / 1000;
            portEXIT_CRITICAL(&s_input_lock);
            ESP_LOGI(TAG,
                     "key=%s age=%lld ms set=(%.0f cm/s, %.0f deg/s) estop=%s fault=%s action=%s rem=(%+.1f,%+.1f cm,%+.1f deg) odom=(%.1f, %.1f cm, %.1f deg) body=(%+.1f,%+.1f cm/s,%+.1f deg/s)",
                     drive_name(key), (long long)key_age_ms,
                     linear_cm_s, angular_deg_s,
                     safety.emergency_stopped ? "ON" : "off", fault_name(safety.fault),
                     action_state_name(action.state), action.remaining_x_m * 100.0f,
                     action.remaining_y_m * 100.0f,
                     action.remaining_yaw_rad * 180.0f / 3.14159265f,
                     (float)odom.x_m * 100.0f,
                     (float)odom.y_m * 100.0f,
                     (float)odom.yaw_rad * 180.0f / 3.14159265f,
                     odom.vx_mps * 100.0f, odom.vy_mps * 100.0f,
                     odom.wz_rad_s * 180.0f / 3.14159265f);
            for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
                ESP_LOGI(TAG, "M%d target=%+.1f measured=%+.1f cm/s pwm=%+.0f%% encoder=%ld delta=%ld",
                         i + 1, wheels[i].target_mps * 100.0f,
                         wheels[i].measured_mps * 100.0f,
                         wheels[i].signed_duty * 100.0f,
                         (long)wheels[i].encoder_count, (long)wheels[i].encoder_delta);
            }
        }
        vTaskDelay(pdMS_TO_TICKS(500));
    }
}

static void print_help(void)
{
    ESP_LOGI(TAG, "W/S=forward/back, A/D=CCW/CW turn, Q/E=left/right strafe");
    ESP_LOGI(TAG, "G/H=linear speed +/-, T/Y=turn speed +/-; X=reset odometry");
    ESP_LOGI(TAG, "I/K=forward/back 150 mm, J/L=CCW/CW 45 deg, U/O=left/right 130 mm (one-shot)");
    ESP_LOGW(TAG, "Z=immediate latched stop; C=clear manual stop only. Movement key expires after %u ms without repeat.",
             KEY_REPEAT_TIMEOUT_MS);
    ESP_LOGI(TAG, "Speed settings: %.0f-%.0f cm/s, %.0f-%.0f deg/s; ?=help.",
             LINEAR_SPEED_MIN_CM_S, LINEAR_SPEED_MAX_CM_S,
             ANGULAR_SPEED_MIN_DEG_S, ANGULAR_SPEED_MAX_DEG_S);
}

static void start_relative_action(char key)
{
    const int64_t now_us = esp_timer_get_time();
    xSemaphoreTake(s_command_mutex, portMAX_DELAY);
    float linear_cm_s, turn_deg_s;
    bool estop, busy, repeated;
    portENTER_CRITICAL(&s_input_lock);
    repeated = s_last_action_key == key &&
               (uint64_t)(now_us - s_last_action_key_us) <
                   (uint64_t)ACTION_REPEAT_GAP_MS * 1000ULL;
    s_last_action_key = key;
    s_last_action_key_us = now_us;
    linear_cm_s = s_linear_speed_cm_s;
    turn_deg_s = s_angular_speed_deg_s;
    estop = s_estop_latched;
    busy = s_action_active;
    portEXIT_CRITICAL(&s_input_lock);

    if (repeated) {
        xSemaphoreGive(s_command_mutex);
        return;
    }
    if (estop || busy) {
        ESP_LOGW(TAG, "RX %c ignored: %s", key, estop ? "estop latched" : "action already running");
        xSemaphoreGive(s_command_mutex);
        return;
    }

    const bool turn = key == 'j' || key == 'l';
    const float amount = turn ? 45.0f : (key == 'u' || key == 'o' ? 13.0f : 15.0f);
    const float speed = turn ? turn_deg_s : linear_cm_s;
    if (speed <= 0.0f) {
        ESP_LOGW(TAG, "RX %c ignored: set a positive speed for this action", key);
        xSemaphoreGive(s_command_mutex);
        return;
    }
    const uint32_t timeout_ms = (uint32_t)ceilf(1000.0f * amount / speed) +
                                ACTION_TIMEOUT_MARGIN_MS;
    portENTER_CRITICAL(&s_input_lock);
    s_latest_drive_key = DRIVE_NONE;
    s_action_active = true;
    s_active_action_key = key;
    portEXIT_CRITICAL(&s_input_lock);
    esp_err_t err;
    switch (key) {
    case 'i': err = chassis_forward_cm(15.0f, linear_cm_s, timeout_ms); break;
    case 'k': err = chassis_backward_cm(15.0f, linear_cm_s, timeout_ms); break;
    case 'j': err = chassis_rotate_deg(45.0f, turn_deg_s, timeout_ms); break;
    case 'l': err = chassis_rotate_deg(-45.0f, turn_deg_s, timeout_ms); break;
    case 'u': err = chassis_strafe_left_cm(13.0f, linear_cm_s, timeout_ms); break;
    default:  err = chassis_strafe_right_cm(13.0f, linear_cm_s, timeout_ms); break;
    }
    if (err == ESP_OK) {
        ESP_LOGI(TAG, "RX %c action started: %.0f %s at %.0f %s, timeout=%lu ms",
                 key, turn ? amount : amount * 10.0f, turn ? "deg" : "mm",
                 speed, turn ? "deg/s" : "cm/s", (unsigned long)timeout_ms);
    } else {
        portENTER_CRITICAL(&s_input_lock);
        s_action_active = false;
        portEXIT_CRITICAL(&s_input_lock);
        (void)chassis_stop();
        ESP_LOGE(TAG, "RX %c action rejected: %s", key, esp_err_to_name(err));
    }
    xSemaphoreGive(s_command_mutex);
}

static void handle_key(int key)
{
    if (key >= 'A' && key <= 'Z') key += 'a' - 'A';
    switch (key) {
    case 'w': set_drive_key(DRIVE_FORWARD); break;
    case 's': set_drive_key(DRIVE_BACKWARD); break;
    case 'a': set_drive_key(DRIVE_TURN_LEFT); break;
    case 'd': set_drive_key(DRIVE_TURN_RIGHT); break;
    case 'q': set_drive_key(DRIVE_STRAFE_LEFT); break;
    case 'e': set_drive_key(DRIVE_STRAFE_RIGHT); break;
    case 'g':
    case 'h': {
        portENTER_CRITICAL(&s_input_lock);
        const float delta = key == 'g' ? LINEAR_SPEED_STEP_CM_S : -LINEAR_SPEED_STEP_CM_S;
        s_linear_speed_cm_s = clamp_speed(s_linear_speed_cm_s + delta,
                                          LINEAR_SPEED_MIN_CM_S, LINEAR_SPEED_MAX_CM_S);
        const float speed_cm_s = s_linear_speed_cm_s;
        portEXIT_CRITICAL(&s_input_lock);
        ESP_LOGI(TAG, "Translation speed: %.0f cm/s", speed_cm_s);
        break;
    }
    case 't':
    case 'y': {
        portENTER_CRITICAL(&s_input_lock);
        const float delta = key == 't' ? ANGULAR_SPEED_STEP_DEG_S : -ANGULAR_SPEED_STEP_DEG_S;
        s_angular_speed_deg_s = clamp_speed(s_angular_speed_deg_s + delta,
                                            ANGULAR_SPEED_MIN_DEG_S, ANGULAR_SPEED_MAX_DEG_S);
        const float speed_deg_s = s_angular_speed_deg_s;
        portEXIT_CRITICAL(&s_input_lock);
        ESP_LOGI(TAG, "Turn speed: %.0f deg/s", speed_deg_s);
        break;
    }
    case 'i': case 'k': case 'j': case 'l': case 'u': case 'o':
        start_relative_action((char)key);
        break;
    case 'x': {
        xSemaphoreTake(s_command_mutex, portMAX_DELAY);
        portENTER_CRITICAL(&s_input_lock);
        const bool busy = s_action_active;
        s_latest_drive_key = DRIVE_NONE;
        portEXIT_CRITICAL(&s_input_lock);
        esp_err_t err = busy ? ESP_ERR_INVALID_STATE : chassis_stop();
        if (err == ESP_OK) err = chassis_reset_odometry();
        if (err == ESP_OK) ESP_LOGI(TAG, "Odometry reset to (0, 0, 0)");
        else ESP_LOGW(TAG, "Odometry reset refused (stop first): %s", esp_err_to_name(err));
        xSemaphoreGive(s_command_mutex);
        break;
    }
    case 'z': {
        xSemaphoreTake(s_command_mutex, portMAX_DELAY);
        portENTER_CRITICAL(&s_input_lock);
        s_latest_drive_key = DRIVE_NONE;
        s_estop_latched = true;
        s_action_active = false;
        portEXIT_CRITICAL(&s_input_lock);
        const esp_err_t err = chassis_emergency_stop();
        if (err == ESP_OK) ESP_LOGE(TAG, "EMERGENCY STOP LATCHED; press c to clear");
        else ESP_LOGE(TAG, "Emergency stop failed: %s", esp_err_to_name(err));
        xSemaphoreGive(s_command_mutex);
        break;
    }
    case 'c': {
        xSemaphoreTake(s_command_mutex, portMAX_DELAY);
        const esp_err_t err = chassis_clear_emergency_stop();
        if (err == ESP_OK) {
            portENTER_CRITICAL(&s_input_lock);
            s_estop_latched = false;
            s_latest_drive_key = DRIVE_NONE;
            s_last_movement_key_us = esp_timer_get_time();
            portEXIT_CRITICAL(&s_input_lock);
            ESP_LOGW(TAG, "Emergency stop cleared; movement requires a fresh keypress");
        } else {
            chassis_safety_status_t safety;
            if (chassis_get_safety_status(&safety) == ESP_OK &&
                safety.fault != CHASSIS_FAULT_NONE) {
                ESP_LOGE(TAG, "Hardware fault %s is latched; inspect hardware and reboot",
                         fault_name(safety.fault));
            } else {
                ESP_LOGE(TAG, "Unable to clear emergency stop: %s", esp_err_to_name(err));
            }
        }
        xSemaphoreGive(s_command_mutex);
        break;
    }
    case '?': print_help(); break;
    case '\r': case '\n': case EOF: break;
    default: ESP_LOGW(TAG, "Unknown key. Press h for controls."); break;
    }
}

void app_main(void)
{
    chassis_control_config_t config;
    chassis_control_get_default_config(&config);
    ESP_ERROR_CHECK(chassis_control_init(&config));
    s_command_mutex = xSemaphoreCreateMutex();
    if (s_command_mutex == NULL) {
        ESP_LOGE(TAG, "Unable to create command mutex; stopping chassis");
        (void)chassis_emergency_stop();
        return;
    }

    ESP_LOGW(TAG, "Wheels must be lifted clear of the floor for initial polarity checks.");
    ESP_LOGI(TAG, "1040 counts/rev is Yahboom 310 nominal (1:20, 13-line, x4).");
    print_help();

    if (xTaskCreate(teleop_task, "chassis_teleop", 3072, NULL, 6, NULL) != pdPASS ||
        xTaskCreate(status_task, "chassis_status", 3072, NULL, 4, NULL) != pdPASS) {
        ESP_LOGE(TAG, "Unable to create teleop/status task; stopping chassis");
        (void)chassis_emergency_stop();
        return;
    }

    /* The terminal transports keypresses, not key-up events. Auto-repeat of
     * the held key refreshes a 700 ms lease; old commands are overwritten. */
    while (true) {
        const int key = getchar();
        if (key == EOF) {
            vTaskDelay(pdMS_TO_TICKS(20));
            continue;
        }
        handle_key(key);
    }
}

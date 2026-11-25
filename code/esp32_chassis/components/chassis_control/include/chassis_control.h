#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "esp_err.h"

#ifdef __cplusplus
extern "C" {
#endif

/* Wheel indices are the confirmed physical board mapping. */
typedef enum {
    CHASSIS_WHEEL_FRONT_LEFT = 0,  /* M1 */
    CHASSIS_WHEEL_REAR_LEFT,       /* M2 */
    CHASSIS_WHEEL_FRONT_RIGHT,     /* M3 */
    CHASSIS_WHEEL_REAR_RIGHT,      /* M4 */
    CHASSIS_WHEEL_COUNT,
} chassis_wheel_t;

typedef enum {
    CHASSIS_ACTION_IDLE = 0,
    CHASSIS_ACTION_RUNNING,
    CHASSIS_ACTION_SUCCEEDED,
    CHASSIS_ACTION_CANCELLED,
    CHASSIS_ACTION_TIMED_OUT,
    CHASSIS_ACTION_FAULT,
} chassis_action_state_t;

typedef enum {
    CHASSIS_FAULT_NONE = 0,
    CHASSIS_FAULT_ENCODER_READ,
    CHASSIS_FAULT_MOTOR_OUTPUT,
} chassis_fault_t;

typedef struct {
    bool emergency_stopped;
    chassis_fault_t fault;
} chassis_safety_status_t;

typedef struct {
    double x_m;
    double y_m;
    double yaw_rad;
    float vx_mps;
    float vy_mps;
    float wz_rad_s;
} chassis_odometry_t;

/* Snapshot of the 200 Hz controller, ordered M1 FL, M2 RL, M3 FR, M4 RR.
 * Measured speed uses a rolling four-sample encoder window (20 ms at the
 * default period). encoder_delta is the latest control-period raw count.
 * Speeds and duty use logical forward polarity; raw counts keep PCNT polarity. */
typedef struct {
    float target_mps;
    float measured_mps;
    float signed_duty;
    int32_t encoder_count;
    int32_t encoder_delta;
} chassis_wheel_state_t;

typedef struct {
    chassis_action_state_t state;
    float remaining_x_m;
    float remaining_y_m;
    float remaining_yaw_rad;
} chassis_action_status_t;

typedef struct {
    float kp;
    float ki;
    float kd;
} chassis_pid_gains_t;

/* One source-edit location for the default gains used by all four wheels.
 * Do not write this object at runtime; use chassis_set_pid_gains() instead. */
extern const chassis_pid_gains_t chassis_default_pid_gains;

typedef struct {
    float wheel_diameter_m;
    float wheelbase_x_m; /* longitudinal distance between wheel centers */
    float wheelbase_y_m; /* lateral distance between wheel centers */
    float counts_per_wheel_rev;
    int8_t motor_polarity[CHASSIS_WHEEL_COUNT];
    int8_t encoder_polarity[CHASSIS_WHEEL_COUNT];
    float pid_kp;
    float pid_ki;
    float pid_kd;
    float minimum_duty; /* open-loop breakaway feedforward, 0..1; calibrate on hardware */
    float maximum_duty; /* output limit, 0..1 */
    float maximum_wheel_speed_mps;
    float maximum_linear_speed_mps;
    float maximum_angular_speed_rad_s;
    float linear_acceleration_mps2;
    float angular_acceleration_rad_s2;
    uint32_t velocity_command_timeout_ms;
    uint32_t control_period_ms;
} chassis_control_config_t;

/* Defaults: 65 mm wheels, Yahboom 310 nominal 1040 counts/rev with x4 PCNT,
 * and provisional 164x159 mm wheel-center spacing from the previous cohort
 * URDF. Confirm the motor variant and measure wheel geometry on this chassis. */
void chassis_control_get_default_config(chassis_control_config_t *config);
esp_err_t chassis_control_init(const chassis_control_config_t *config);

/* Opt-in relative IMU heading for zero-yaw translations. Enable while idle;
 * ESP_ERR_NOT_FOUND means the gyro is not ready. A later sensor outage stops
 * the active translation and leaves the setting enabled for new commands.
 * Disabling takes effect immediately. Explicit turns use wheel odometry. */
esp_err_t chassis_set_imu_correction(bool enabled);

typedef struct {
    bool enabled;           /* User preference for this boot. */
    bool active;            /* A translation currently has a valid reference. */
    float deviation_rad;    /* Actual yaw minus segment start; positive is CCW. */
    float correction_rad_s; /* Slew-limited body yaw command while holding heading. */
    uint32_t loss_count;    /* Active translations interrupted by loss of heading. */
} chassis_heading_status_t;

void chassis_get_heading_status(chassis_heading_status_t *status);

/* Velocity commands are leased: refresh by calling periodically, otherwise the
 * chassis ramps to zero after velocity_command_timeout_ms. Positive X is
 * forward, positive Y is left, positive yaw is counter-clockwise. A relative
 * action must be explicitly cancelled/stopped before velocity mode is entered. */
esp_err_t chassis_set_velocity(float vx_mps, float vy_mps, float wz_rad_s);

/* Relative pose action in the chassis frame at action start. Non-blocking;
 * query chassis_get_action_status() until the action completes. */
esp_err_t chassis_move_relative(float dx_m, float dy_m, float dyaw_rad,
                                float max_linear_speed_mps,
                                float max_angular_speed_rad_s,
                                uint32_t timeout_ms);

/* Convenience wrappers; distances are non-negative; rotation angle is signed
 * (positive is CCW, negative is CW); speed magnitudes must be positive. */
esp_err_t chassis_forward_cm(float distance_cm, float speed_cm_s, uint32_t timeout_ms);
esp_err_t chassis_backward_cm(float distance_cm, float speed_cm_s, uint32_t timeout_ms);
esp_err_t chassis_strafe_left_cm(float distance_cm, float speed_cm_s, uint32_t timeout_ms);
esp_err_t chassis_strafe_right_cm(float distance_cm, float speed_cm_s, uint32_t timeout_ms);
esp_err_t chassis_rotate_deg(float angle_deg, float speed_deg_s, uint32_t timeout_ms);

/* Translation always comes from the encoders. During a heading hold, yaw and
 * yaw rate use the gyro, referenced to the odometry frame at command start. */
esp_err_t chassis_get_odometry(chassis_odometry_t *odometry);
esp_err_t chassis_get_wheel_states(chassis_wheel_state_t states[CHASSIS_WHEEL_COUNT]);
esp_err_t chassis_get_action_status(chassis_action_status_t *status);
esp_err_t chassis_get_safety_status(chassis_safety_status_t *status);
esp_err_t chassis_reset_odometry(void);
esp_err_t chassis_cancel_action(void);
esp_err_t chassis_stop(void);
/* Immediate motor-output stop (task context only). A hardware fault is latched
 * separately and cannot be cleared with chassis_clear_emergency_stop(); after
 * checking the hardware, reboot the controller to clear a fault. */
esp_err_t chassis_emergency_stop(void);
esp_err_t chassis_clear_emergency_stop(void);
esp_err_t chassis_set_pid_gains(float kp, float ki, float kd);

#ifdef __cplusplus
}
#endif

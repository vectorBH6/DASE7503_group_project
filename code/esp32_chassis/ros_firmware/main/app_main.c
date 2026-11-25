#include <stdbool.h>
#include <stdint.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

#include "chassis_control.h"
#include "imu.h"
#include "microros_bridge.h"
#include "servo.h"

#include "esp_err.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "rcl/rcl.h"
#include "rclc/executor.h"
#include "rclc/rclc.h"
#include "rmw/qos_profiles.h"
#include "rmw_microros/rmw_microros.h"
#include "rmw_microxrcedds_c/config.h"

#include "chassis_interfaces/msg/chassis_status.h"
#include "chassis_interfaces/msg/relative_move.h"
#include "chassis_interfaces/msg/servo_command.h"
#include "chassis_interfaces/msg/servo_status.h"
#include "geometry_msgs/msg/twist.h"
#include "std_msgs/msg/bool.h"
#include "std_msgs/msg/u_int32.h"
#include "std_srvs/srv/set_bool.h"

#define ROS_TASK_STACK_BYTES 16000
#define ROS_TASK_PRIORITY 5
#define ROS_EXECUTOR_PERIOD_MS 10
#define ROS_SPIN_TIMEOUT_MS 1
#define STATUS_PERIOD_US 100000LL
#define PING_PERIOD_US 1000000LL
#define AGENT_PING_TIMEOUT_MS 100

/* Five subscriptions and one service share the micro-ROS input history. */
_Static_assert(RMW_UXRCE_MAX_HISTORY >= 6,
               "Rebuild the cached micro-ROS library with this project's app-colcon.meta");

/* All ROS entities and these message instances belong to the one ROS task. */
static rcl_publisher_t s_chassis_status_publisher;
static rcl_publisher_t s_servo_status_publisher;
static rcl_subscription_t s_move_subscription;
static rcl_subscription_t s_velocity_subscription;
static rcl_subscription_t s_cancel_subscription;
static rcl_subscription_t s_estop_subscription;
static rcl_subscription_t s_servo_subscription;
static rcl_service_t s_imu_heading_service;
static std_srvs__srv__SetBool_Request s_imu_request;
static char s_imu_reply_text[256];
static std_srvs__srv__SetBool_Response s_imu_reply = {
    .message = {.data = s_imu_reply_text, .capacity = sizeof(s_imu_reply_text)},
};

static chassis_interfaces__msg__RelativeMove s_move_rx;
static chassis_interfaces__msg__ChassisStatus s_chassis_status_tx;
static chassis_interfaces__msg__ServoCommand s_servo_rx;
static chassis_interfaces__msg__ServoStatus s_servo_status_tx;
static geometry_msgs__msg__Twist s_velocity_rx;
static std_msgs__msg__UInt32 s_cancel_rx;
static std_msgs__msg__Bool s_estop_rx;

static uint32_t s_last_move_request_id;
static uint32_t s_action_request_id;
static bool s_publish_error;

static void note_publish_error(void)
{
    s_publish_error = true;
    (void)chassis_emergency_stop();
}

static uint8_t ros_action_state(chassis_action_state_t state)
{
    switch (state) {
    case CHASSIS_ACTION_RUNNING: return chassis_interfaces__msg__ChassisStatus__ACTION_RUNNING;
    case CHASSIS_ACTION_SUCCEEDED: return chassis_interfaces__msg__ChassisStatus__ACTION_SUCCEEDED;
    case CHASSIS_ACTION_CANCELLED: return chassis_interfaces__msg__ChassisStatus__ACTION_CANCELLED;
    case CHASSIS_ACTION_TIMED_OUT: return chassis_interfaces__msg__ChassisStatus__ACTION_TIMED_OUT;
    case CHASSIS_ACTION_FAULT: return chassis_interfaces__msg__ChassisStatus__ACTION_FAULT;
    case CHASSIS_ACTION_IDLE:
    default: return chassis_interfaces__msg__ChassisStatus__ACTION_IDLE;
    }
}

static uint8_t ros_fault(chassis_fault_t fault)
{
    switch (fault) {
    case CHASSIS_FAULT_ENCODER_READ: return chassis_interfaces__msg__ChassisStatus__FAULT_ENCODER_READ;
    case CHASSIS_FAULT_MOTOR_OUTPUT: return chassis_interfaces__msg__ChassisStatus__FAULT_MOTOR_OUTPUT;
    case CHASSIS_FAULT_NONE:
    default: return chassis_interfaces__msg__ChassisStatus__FAULT_NONE;
    }
}

static void publish_chassis_status(void)
{
    chassis_action_status_t action;
    chassis_safety_status_t safety;
    chassis_odometry_t odometry;
    chassis_wheel_state_t wheels[CHASSIS_WHEEL_COUNT];
    if (chassis_get_action_status(&action) != ESP_OK ||
        chassis_get_safety_status(&safety) != ESP_OK ||
        chassis_get_odometry(&odometry) != ESP_OK ||
        chassis_get_wheel_states(wheels) != ESP_OK) {
        return;
    }

    s_chassis_status_tx.action_id = s_action_request_id;
    s_chassis_status_tx.action_state = ros_action_state(action.state);
    s_chassis_status_tx.fault = ros_fault(safety.fault);
    s_chassis_status_tx.emergency_stopped = safety.emergency_stopped;
    s_chassis_status_tx.remaining_x_m = action.remaining_x_m;
    s_chassis_status_tx.remaining_y_m = action.remaining_y_m;
    s_chassis_status_tx.remaining_yaw_rad = action.remaining_yaw_rad;
    s_chassis_status_tx.x_m = odometry.x_m;
    s_chassis_status_tx.y_m = odometry.y_m;
    s_chassis_status_tx.yaw_rad = odometry.yaw_rad;
    s_chassis_status_tx.vx_mps = odometry.vx_mps;
    s_chassis_status_tx.vy_mps = odometry.vy_mps;
    s_chassis_status_tx.wz_rad_s = odometry.wz_rad_s;
    for (int i = 0; i < CHASSIS_WHEEL_COUNT; ++i) {
        s_chassis_status_tx.wheel_target_mps[i] = wheels[i].target_mps;
        s_chassis_status_tx.wheel_measured_mps[i] = wheels[i].measured_mps;
        s_chassis_status_tx.wheel_duty[i] = wheels[i].signed_duty;
        s_chassis_status_tx.wheel_encoder_count[i] = wheels[i].encoder_count;
    }
    if (rcl_publish(&s_chassis_status_publisher, &s_chassis_status_tx, NULL) != RCL_RET_OK) {
        note_publish_error();
    }
}

static void on_move(const void *message)
{
    if (s_publish_error) return;
    const chassis_interfaces__msg__RelativeMove *move = message;
    if (move->request_id == 0 || move->request_id <= s_last_move_request_id) {
        return;  /* Never replay a request on duplicate delivery. */
    }
    s_last_move_request_id = move->request_id;
    s_chassis_status_tx.last_command_id = move->request_id;

    float angular_limit = move->max_angular_speed_rad_s;
    float linear_limit = move->max_linear_speed_mps;
    const bool axial_translation = move->dyaw_rad == 0.0f &&
        ((move->dx_m != 0.0f) != (move->dy_m != 0.0f));
    if (axial_translation) {
        const float encoder_yaw_limit = 0.1f;
        chassis_heading_status_t heading;
        chassis_get_heading_status(&heading);
        if (!isfinite(angular_limit) || angular_limit <= 0.0f) {
            /* Legacy single-axis publishers omitted the secondary speed. */
            angular_limit = encoder_yaw_limit;
        } else if (!heading.enabled) {
            angular_limit = fminf(angular_limit, encoder_yaw_limit);
        }
    } else if (move->dx_m == 0.0f && move->dy_m == 0.0f && move->dyaw_rad != 0.0f) {
        /* Preserve the in-place rotation helper's translation limit. */
        linear_limit = 0.1f;
    }
    const esp_err_t err = chassis_move_relative(
        move->dx_m, move->dy_m, move->dyaw_rad,
        linear_limit, angular_limit, move->timeout_ms);
    s_chassis_status_tx.last_command_error = (int32_t)err;
    if (err == ESP_OK) {
        s_action_request_id = move->request_id;
        s_chassis_status_tx.last_command_result =
            chassis_interfaces__msg__ChassisStatus__COMMAND_ACCEPTED;
    } else {
        s_chassis_status_tx.last_command_result =
            chassis_interfaces__msg__ChassisStatus__COMMAND_REJECTED;
    }
    publish_chassis_status();
}

static void on_velocity(const void *message)
{
    if (s_publish_error) return;
    const geometry_msgs__msg__Twist *velocity = message;
    /* Invalid input, E-stop, or an active relative action are rejected by the
     * chassis component. A rejected Twist never preempts an action. */
    (void)chassis_set_velocity((float)velocity->linear.x,
                               (float)velocity->linear.y,
                               (float)velocity->angular.z);
}

static void on_cancel(const void *message)
{
    if (s_publish_error) return;
    const std_msgs__msg__UInt32 *cancel = message;
    chassis_action_status_t action;
    if (cancel->data != 0 && cancel->data == s_action_request_id &&
        chassis_get_action_status(&action) == ESP_OK &&
        action.state == CHASSIS_ACTION_RUNNING) {
        (void)chassis_cancel_action();
        publish_chassis_status();
    }
}

static void on_imu_heading(const void *request, void *response)
{
    const std_srvs__srv__SetBool_Request *command = request;
    std_srvs__srv__SetBool_Response *reply = response;
    const esp_err_t err = s_publish_error ? ESP_FAIL : chassis_set_imu_correction(command->data);
    reply->success = err == ESP_OK;
    const char *text;
    if (err == ESP_OK) {
        text = command->data ? "IMU heading correction enabled" : "IMU heading correction disabled";
    } else if (err == ESP_ERR_NOT_FOUND) {
        text = "IMU unavailable or calibrating; keep the chassis still and retry";
    } else if (err == ESP_ERR_INVALID_STATE) {
        text = "Stop the chassis before enabling IMU heading correction";
    } else {
        text = esp_err_to_name(err);
    }
    chassis_heading_status_t heading;
    chassis_get_heading_status(&heading);
    const float deg_per_rad = 57.2957795f;
    double gyro_yaw;
    float gyro_rate;
    uint32_t epoch;
    const bool fresh = imu_heading_read(&gyro_yaw, &gyro_rate, &epoch);
    snprintf(reply->message.data, reply->message.capacity,
             "%s | enabled=%d active=%d deviation_deg=%+.1f correction_deg_s=%+.1f "
             "gyro_yaw_deg=%+.1f epoch=%lu losses=%lu last_imu_err=%s",
             text, heading.enabled, heading.active, heading.deviation_rad * deg_per_rad,
             heading.correction_rad_s * deg_per_rad, fresh ? gyro_yaw * deg_per_rad : NAN,
             (unsigned long)epoch, (unsigned long)heading.loss_count,
             esp_err_to_name(imu_heading_last_error()));
    reply->message.size = strlen(reply->message.data);
}

static void on_estop(const void *message)
{
    const std_msgs__msg__Bool *command = message;
    if (s_publish_error && !command->data) return;
    if (command->data) {
        (void)chassis_emergency_stop();
    } else {
        (void)chassis_clear_emergency_stop();
    }
    publish_chassis_status();
}

static void on_servo(const void *message)
{
    if (s_publish_error) return;
    const chassis_interfaces__msg__ServoCommand *command = message;
    s_servo_status_tx.request_id = command->request_id;
    s_servo_status_tx.servo_id = command->servo_id;
    s_servo_status_tx.angle_deg = command->angle_deg;
    s_servo_status_tx.pulse_us = 0;

    esp_err_t err = ESP_ERR_INVALID_ARG;
    if (command->servo_id >= 1 && command->servo_id <= SERVO_COUNT) {
        const servo_id_t servo = (servo_id_t)(command->servo_id - 1);
        err = command->speed_deg_s == 0.0f
            ? servo_set_angle_deg(servo, command->angle_deg)
            : servo_move_smooth_deg_at_speed(servo, command->angle_deg,
                                             command->speed_deg_s);
        if (err == ESP_OK) err = servo_get_target_pulse_us(servo, &s_servo_status_tx.pulse_us);
    }
    s_servo_status_tx.accepted = err == ESP_OK;
    s_servo_status_tx.error_code = (int32_t)err;
    if (rcl_publish(&s_servo_status_publisher, &s_servo_status_tx, NULL) != RCL_RET_OK) {
        note_publish_error();
    }
}

static void stop_on_ros_failure(void)
{
    (void)chassis_emergency_stop();
    /* Freeze an in-progress servo sweep but keep its last PWM, so a loaded
     * lift is not released by loss of the serial link. */
    (void)servo_hold_all();
    /* Do not automatically clear the stop or replay an old ROS command.
     * Reset the ESP32 after restoring the Agent connection. */
    vTaskDelete(NULL);
}

#define CHECK_RCL(expression) do { if ((expression) != RCL_RET_OK) goto ros_failure; } while (0)

static void ros_task(void *argument)
{
    (void)argument;
    while (rmw_uros_ping_agent(AGENT_PING_TIMEOUT_MS, 1) != RMW_RET_OK) {
        vTaskDelay(pdMS_TO_TICKS(500));
    }

    rcl_allocator_t allocator = rcl_get_default_allocator();
    rclc_support_t support;
    rcl_node_t node = rcl_get_zero_initialized_node();
    rclc_executor_t executor = rclc_executor_get_zero_initialized_executor();

    CHECK_RCL(rclc_support_init(&support, 0, NULL, &allocator));
    CHECK_RCL(rclc_node_init_default(&node, "esp32_chassis", "", &support));
    CHECK_RCL(rclc_publisher_init_default(
        &s_chassis_status_publisher, &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(chassis_interfaces, msg, ChassisStatus),
        "/chassis/status"));
    CHECK_RCL(rclc_publisher_init_default(
        &s_servo_status_publisher, &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(chassis_interfaces, msg, ServoStatus),
        "/servo/status"));
    CHECK_RCL(rclc_subscription_init_default(
        &s_move_subscription, &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(chassis_interfaces, msg, RelativeMove),
        "/chassis/move"));
    /* A newer Twist supersedes the old one. Leave slots for the other commands. */
    rmw_qos_profile_t velocity_qos = rmw_qos_profile_default;
    velocity_qos.depth = 1;
    CHECK_RCL(rclc_subscription_init(
        &s_velocity_subscription, &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(geometry_msgs, msg, Twist),
        "/cmd_vel", &velocity_qos));
    CHECK_RCL(rclc_subscription_init_default(
        &s_cancel_subscription, &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, UInt32),
        "/chassis/cancel"));
    CHECK_RCL(rclc_subscription_init_default(
        &s_estop_subscription, &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Bool),
        "/chassis/estop"));
    CHECK_RCL(rclc_subscription_init_default(
        &s_servo_subscription, &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(chassis_interfaces, msg, ServoCommand),
        "/servo/command"));

    CHECK_RCL(rclc_service_init_default(
        &s_imu_heading_service, &node, ROSIDL_GET_SRV_TYPE_SUPPORT(std_srvs, srv, SetBool),
        "/chassis/imu_heading"));
    CHECK_RCL(rclc_executor_init(&executor, &support.context, 6, &allocator));
    CHECK_RCL(rclc_executor_add_subscription(
        &executor, &s_move_subscription, &s_move_rx, on_move, ON_NEW_DATA));
    CHECK_RCL(rclc_executor_add_subscription(
        &executor, &s_velocity_subscription, &s_velocity_rx, on_velocity, ON_NEW_DATA));
    CHECK_RCL(rclc_executor_add_subscription(
        &executor, &s_cancel_subscription, &s_cancel_rx, on_cancel, ON_NEW_DATA));
    CHECK_RCL(rclc_executor_add_subscription(
        &executor, &s_estop_subscription, &s_estop_rx, on_estop, ON_NEW_DATA));
    CHECK_RCL(rclc_executor_add_subscription(
        &executor, &s_servo_subscription, &s_servo_rx, on_servo, ON_NEW_DATA));
    CHECK_RCL(rclc_executor_add_service(
        &executor, &s_imu_heading_service, &s_imu_request, &s_imu_reply, on_imu_heading));

    int64_t last_status_us = 0;
    int64_t last_ping_us = esp_timer_get_time();
    TickType_t last_wake = xTaskGetTickCount();
    for (;;) {
        const rcl_ret_t spin_result = rclc_executor_spin_some(
            &executor, RCL_MS_TO_NS(ROS_SPIN_TIMEOUT_MS));
        if (spin_result != RCL_RET_OK && spin_result != RCL_RET_TIMEOUT) {
            goto ros_failure;
        }
        if (s_publish_error) goto ros_failure;
        const int64_t now_us = esp_timer_get_time();
        if (now_us - last_status_us >= STATUS_PERIOD_US) {
            publish_chassis_status();
            if (s_publish_error) goto ros_failure;
            last_status_us = now_us;
        }
        if (now_us - last_ping_us >= PING_PERIOD_US) {
            if (rmw_uros_ping_agent(AGENT_PING_TIMEOUT_MS, 1) != RMW_RET_OK) {
                goto ros_failure;
            }
            last_ping_us = now_us;
        }
        /* Target a 100 Hz receive opportunity; UART, callbacks and Agent ping
         * can still delay a cycle, so this is not a hard real-time guarantee. */
        vTaskDelayUntil(&last_wake, pdMS_TO_TICKS(ROS_EXECUTOR_PERIOD_MS));
    }

ros_failure:
    stop_on_ros_failure();
}

void app_main(void)
{
    if (chassis_control_init(NULL) != ESP_OK) return;
    const esp_err_t imu_err = imu_heading_start();
    if (imu_err != ESP_OK) {
        ESP_LOGW("chassis_ros", "IMU heading unavailable: %s", esp_err_to_name(imu_err));
    }
    if (servo_init() != ESP_OK || microros_bridge_init_serial_transport() != ESP_OK) {
        (void)chassis_emergency_stop();
        (void)servo_disable_all();
        return;
    }
    if (xTaskCreate(ros_task, "chassis_ros", ROS_TASK_STACK_BYTES, NULL,
                    ROS_TASK_PRIORITY, NULL) != pdPASS) {
        (void)chassis_emergency_stop();
        (void)servo_disable_all();
    }
}

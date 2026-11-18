#include <stdint.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include <rcl/rcl.h>
#include <rclc/executor.h>
#include <rclc/rclc.h>
#include <std_msgs/msg/int32.h>

#include "microros_bridge.h"

#define MICROROS_PUBLISH_PERIOD_MS 1000

static rcl_publisher_t s_publisher;
static std_msgs__msg__Int32 s_message;

/* Keep the UART silent: it is the XRCE-DDS link, not a human-readable console. */
static void stop_task_on_error(rcl_ret_t result)
{
    if (result != RCL_RET_OK) {
        vTaskDelete(NULL);
    }
}

static void publish_counter(rcl_timer_t *timer, int64_t last_call_time)
{
    (void)last_call_time;
    if (timer != NULL) {
        if (rcl_publish(&s_publisher, &s_message, NULL) == RCL_RET_OK) {
            ++s_message.data;
        }
    }
}

static void microros_task(void *argument)
{
    (void)argument;
    rcl_allocator_t allocator = rcl_get_default_allocator();
    rclc_support_t support;
    rcl_node_t node = rcl_get_zero_initialized_node();
    rcl_timer_t timer = rcl_get_zero_initialized_timer();
    rclc_executor_t executor = rclc_executor_get_zero_initialized_executor();

    rcl_ret_t result = rclc_support_init(&support, 0, NULL, &allocator);
    if (result != RCL_RET_OK) {
        stop_task_on_error(result);
        return;
    }

    result = rclc_node_init_default(&node, "esp32_serial_test", "", &support);
    if (result != RCL_RET_OK) {
        stop_task_on_error(result);
        return;
    }

    result = rclc_publisher_init_default(
        &s_publisher,
        &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Int32),
        "/esp32_test");
    if (result != RCL_RET_OK) {
        stop_task_on_error(result);
        return;
    }

    result = rclc_timer_init_default2(
        &timer,
        &support,
        RCL_MS_TO_NS(MICROROS_PUBLISH_PERIOD_MS),
        publish_counter,
        true);
    if (result != RCL_RET_OK) {
        stop_task_on_error(result);
        return;
    }

    result = rclc_executor_init(&executor, &support.context, 1, &allocator);
    if (result != RCL_RET_OK) {
        stop_task_on_error(result);
        return;
    }
    result = rclc_executor_add_timer(&executor, &timer);
    if (result != RCL_RET_OK) {
        stop_task_on_error(result);
        return;
    }

    s_message.data = 0;
    for (;;) {
        (void)rclc_executor_spin_some(&executor, RCL_MS_TO_NS(100));
        vTaskDelay(pdMS_TO_TICKS(10));
    }
}

void app_main(void)
{
    if (microros_bridge_init_serial_transport() != ESP_OK) {
        return;
    }

    (void)xTaskCreate(microros_task,
                      "microros_task",
                      CONFIG_MICROROS_TEST_TASK_STACK,
                      NULL,
                      CONFIG_MICROROS_TEST_TASK_PRIORITY,
                      NULL);
}

#pragma once

#include "esp_err.h"

/* Select the board's UART0 custom transport for the micro-ROS client. */
esp_err_t microros_bridge_init_serial_transport(void);

#include "microros_bridge.h"

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "board_pins.h"
#include "driver/uart.h"
#include "freertos/FreeRTOS.h"
#include "rmw_microros/rmw_microros.h"
#include "uxr/client/transport.h"

#define MICROROS_UART UART_NUM_0
#define MICROROS_UART_BAUD_RATE 115200
#define MICROROS_UART_BUFFER_SIZE 512

static size_t s_uart_port = MICROROS_UART;

static bool serial_open(struct uxrCustomTransport *transport)
{
    (void)transport;
    const uart_config_t config = {
        .baud_rate = MICROROS_UART_BAUD_RATE,
        .data_bits = UART_DATA_8_BITS,
        .parity = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT,
    };

    if (uart_param_config(MICROROS_UART, &config) != ESP_OK ||
        uart_set_pin(MICROROS_UART, BOARD_UART0_TX_GPIO, BOARD_UART0_RX_GPIO,
                     UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE) != ESP_OK ||
        uart_driver_install(MICROROS_UART, MICROROS_UART_BUFFER_SIZE * 2,
                            MICROROS_UART_BUFFER_SIZE, 0, NULL, 0) != ESP_OK) {
        return false;
    }
    return true;
}

static bool serial_close(struct uxrCustomTransport *transport)
{
    (void)transport;
    return uart_driver_delete(MICROROS_UART) == ESP_OK;
}

static size_t serial_write(struct uxrCustomTransport *transport,
                           const uint8_t *buffer,
                           size_t length,
                           uint8_t *error)
{
    (void)transport;
    (void)error;
    const int written = uart_write_bytes(MICROROS_UART, buffer, length);
    return written > 0 ? (size_t)written : 0;
}

static size_t serial_read(struct uxrCustomTransport *transport,
                          uint8_t *buffer,
                          size_t length,
                          int timeout_ms,
                          uint8_t *error)
{
    (void)transport;
    (void)error;
    const TickType_t timeout_ticks = pdMS_TO_TICKS(timeout_ms > 0 ? timeout_ms : 0);
    const int received = uart_read_bytes(MICROROS_UART, buffer, length, timeout_ticks);
    return received > 0 ? (size_t)received : 0;
}

esp_err_t microros_bridge_init_serial_transport(void)
{
    const rmw_ret_t result = rmw_uros_set_custom_transport(true, &s_uart_port,
                                                            serial_open, serial_close,
                                                            serial_write, serial_read);
    return result == RMW_RET_OK ? ESP_OK : ESP_FAIL;
}

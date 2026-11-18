#include "imu.h"

#include <stdbool.h>
#include <stddef.h>

#include "board_pins.h"
#include "driver/i2c_master.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#define I2C_FREQUENCY_HZ 400000
#define I2C_TIMEOUT_MS 100
#define ICM42670P_ADDR_LOW 0x68
#define ICM42670P_ADDR_HIGH 0x69
#define REG_ACCEL_DATA_X1 0x0B
#define REG_GYRO_CONFIG0 0x20
#define REG_ACCEL_CONFIG0 0x21
#define REG_PWR_MGMT0 0x1F
#define REG_WHO_AM_I 0x75
#define ICM42670P_WHO_AM_I 0x67

static const char *TAG = "imu";
static i2c_master_bus_handle_t s_bus;
static i2c_master_dev_handle_t s_device;
static bool s_initialized;

static esp_err_t read_registers(uint8_t reg, uint8_t *data, size_t length)
{
    return i2c_master_transmit_receive(s_device, &reg, 1, data, length,
                                       pdMS_TO_TICKS(I2C_TIMEOUT_MS));
}

static esp_err_t write_register(uint8_t reg, uint8_t value)
{
    const uint8_t packet[] = {reg, value};
    return i2c_master_transmit(s_device, packet, sizeof(packet),
                               pdMS_TO_TICKS(I2C_TIMEOUT_MS));
}

static int16_t combine_signed_16(uint8_t msb, uint8_t lsb)
{
    return (int16_t)(((uint16_t)msb << 8) | lsb);
}

static esp_err_t find_device(void)
{
    const uint8_t addresses[] = {ICM42670P_ADDR_LOW, ICM42670P_ADDR_HIGH};
    for (size_t i = 0; i < sizeof(addresses); ++i) {
        esp_err_t err = i2c_master_probe(s_bus, addresses[i], I2C_TIMEOUT_MS);
        if (err != ESP_OK) continue;

        const i2c_device_config_t config = {
            .dev_addr_length = I2C_ADDR_BIT_LEN_7,
            .device_address = addresses[i],
            .scl_speed_hz = I2C_FREQUENCY_HZ,
        };
        err = i2c_master_bus_add_device(s_bus, &config, &s_device);
        if (err != ESP_OK) return err;

        uint8_t who_am_i = 0;
        err = read_registers(REG_WHO_AM_I, &who_am_i, 1);
        if (err != ESP_OK) return err;
        ESP_LOGI(TAG, "I2C address 0x%02X, WHO_AM_I=0x%02X", addresses[i], who_am_i);
        return who_am_i == ICM42670P_WHO_AM_I ? ESP_OK : ESP_ERR_NOT_SUPPORTED;
    }
    ESP_LOGE(TAG, "ICM-42670-P not found at 0x68 or 0x69");
    return ESP_ERR_NOT_FOUND;
}

esp_err_t imu_init(void)
{
    if (s_initialized) return ESP_OK;
    const i2c_master_bus_config_t bus_config = {
        .clk_source = I2C_CLK_SRC_DEFAULT,
        .i2c_port = I2C_NUM_0,
        .scl_io_num = BOARD_IMU_I2C_SCL_GPIO,
        .sda_io_num = BOARD_IMU_I2C_SDA_GPIO,
        .glitch_ignore_cnt = 7,
        .flags.enable_internal_pullup = true,
    };
    esp_err_t err = i2c_new_master_bus(&bus_config, &s_bus);
    if (err != ESP_OK) return err;
    err = find_device();
    if (err != ESP_OK) return err;

    /* Verified setup: gyro ±2000 dps and accel ±4 g, both at 400 Hz. */
    err = write_register(REG_GYRO_CONFIG0, 0x07);
    if (err != ESP_OK) return err;
    err = write_register(REG_ACCEL_CONFIG0, 0x47);
    if (err != ESP_OK) return err;
    err = write_register(REG_PWR_MGMT0, 0x0F);
    if (err != ESP_OK) return err;
    vTaskDelay(pdMS_TO_TICKS(50));
    s_initialized = true;
    ESP_LOGI(TAG, "ICM-42670-P ready: accel ±4 g, gyro ±2000 dps, ODR 400 Hz");
    return ESP_OK;
}

esp_err_t imu_read(imu_sample_t *sample)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    if (sample == NULL) return ESP_ERR_INVALID_ARG;
    uint8_t bytes[12];
    esp_err_t err = read_registers(REG_ACCEL_DATA_X1, bytes, sizeof(bytes));
    if (err != ESP_OK) return err;

    for (int axis = 0; axis < 3; ++axis) {
        sample->accel_raw[axis] = combine_signed_16(bytes[axis * 2], bytes[axis * 2 + 1]);
        sample->gyro_raw[axis] = combine_signed_16(bytes[6 + axis * 2], bytes[7 + axis * 2]);
        sample->accel_g[axis] = sample->accel_raw[axis] / 8192.0f;
        sample->gyro_dps[axis] = sample->gyro_raw[axis] / 16.4f;
    }
    return ESP_OK;
}

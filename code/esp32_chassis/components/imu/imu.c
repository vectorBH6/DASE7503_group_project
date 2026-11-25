#include "imu.h"

#include <math.h>
#include <stdbool.h>
#include <stddef.h>

#include "board_pins.h"
#include "driver/i2c_master.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#define I2C_FREQUENCY_HZ 400000
#define I2C_TIMEOUT_MS 10
#define ICM42670P_ADDR_LOW 0x68
#define ICM42670P_ADDR_HIGH 0x69
#define REG_ACCEL_DATA_X1 0x0B
#define REG_GYRO_CONFIG0 0x20
#define REG_GYRO_CONFIG1 0x23
#define REG_ACCEL_CONFIG0 0x21
#define REG_PWR_MGMT0 0x1F
#define REG_INT_SOURCE0 0x2B
#define REG_WHO_AM_I 0x75
#define REG_INT_STATUS_DRDY 0x39
#define ICM42670P_WHO_AM_I 0x67

static const char *TAG = "imu";
static i2c_master_bus_handle_t s_bus;
static i2c_master_dev_handle_t s_device;
static bool s_initialized;

#define HEADING_SAMPLE_MS 10U
#define HEADING_MAX_GAP_US 100000
#define CALIBRATION_SAMPLES 200U
#define RAD_PER_DEG 0.01745329252f

static portMUX_TYPE s_heading_lock = portMUX_INITIALIZER_UNLOCKED;
static bool s_heading_started;
static int64_t s_heading_time_us;
static double s_yaw_rad;
static float s_rate_rad_s;
static uint32_t s_heading_epoch;
static esp_err_t s_heading_last_error = ESP_OK;

static esp_err_t read_registers(uint8_t reg, uint8_t *data, size_t length)
{
    return i2c_master_transmit_receive(s_device, &reg, 1, data, length,
                                       I2C_TIMEOUT_MS);
}

static esp_err_t write_register(uint8_t reg, uint8_t value)
{
    const uint8_t packet[] = {reg, value};
    return i2c_master_transmit(s_device, packet, sizeof(packet),
                               I2C_TIMEOUT_MS);
}

static esp_err_t update_register(uint8_t reg, uint8_t mask, uint8_t value)
{
    uint8_t current;
    esp_err_t err = read_registers(reg, &current, 1);
    if (err != ESP_OK) return err;
    return write_register(reg, (current & ~mask) | value);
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
        if (err == ESP_OK && who_am_i == ICM42670P_WHO_AM_I) {
            ESP_LOGI(TAG, "I2C address 0x%02X, WHO_AM_I=0x%02X", addresses[i], who_am_i);
            return ESP_OK;
        }
        i2c_master_bus_rm_device(s_device);
        s_device = NULL;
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
    esp_err_t err;
    if (s_bus == NULL) {
        err = i2c_new_master_bus(&bus_config, &s_bus);
        if (err != ESP_OK) return err;
    }
    if (s_device == NULL) {
        err = find_device();
        if (err != ESP_OK) return err;
    }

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

typedef struct {
    unsigned count;
    float bias_dps[3];
    float up[3];
} heading_calibration_t;

static float dot3(const float a[3], const float b[3])
{
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}

static bool collect_stationary_sample(heading_calibration_t *cal, const imu_sample_t *sample)
{
    const float accel_norm2 = dot3(sample->accel_g, sample->accel_g);
    bool still = accel_norm2 >= 0.92f * 0.92f && accel_norm2 <= 1.08f * 1.08f;
    for (int i = 0; i < 3; ++i) {
        if (fabsf(sample->gyro_dps[i]) > 2.0f ||
            (cal->count && (fabsf(sample->gyro_dps[i] - cal->bias_dps[i]) > 0.5f ||
                            fabsf(sample->accel_g[i] - cal->up[i]) > 0.04f))) {
            still = false;
        }
    }
    if (!still) {
        *cal = (heading_calibration_t){0};
        return false;
    }
    ++cal->count;
    for (int i = 0; i < 3; ++i) {
        cal->bias_dps[i] += (sample->gyro_dps[i] - cal->bias_dps[i]) / cal->count;
        cal->up[i] += (sample->accel_g[i] - cal->up[i]) / cal->count;
    }
    if (cal->count < CALIBRATION_SAMPLES) return false;
    /* At rest, specific force points up. Project onto this fixed axis so
     * motor acceleration never steers the yaw estimate. */
    const float norm = sqrtf(dot3(cal->up, cal->up));
    for (int i = 0; i < 3; ++i) cal->up[i] /= norm;
    return true;
}

/* INT_STATUS_DRDY is read-to-clear. Only a new set of usable sensor
 * registers can advance the integration clock. After calibration only gyro
 * data contributes to yaw; a bad accelerometer value cannot corrupt it. */
static esp_err_t read_heading_sample(imu_sample_t *sample, bool calibrating)
{
    uint8_t status;
    esp_err_t err = read_registers(REG_INT_STATUS_DRDY, &status, 1);
    if (err != ESP_OK) return err;
    if (!(status & 0x01)) return ESP_ERR_NOT_FINISHED;
    err = imu_read(sample);
    if (err != ESP_OK) return err;
    for (int i = 0; i < 3; ++i) {
        if (sample->gyro_raw[i] == INT16_MIN ||
            (calibrating && sample->accel_raw[i] == INT16_MIN)) {
            return ESP_ERR_INVALID_RESPONSE;
        }
    }
    return ESP_OK;
}

static esp_err_t track_heading(void)
{
    /* DS-000451 §15.30: keep reserved bits and select the 25 Hz gyro LPF
     * before sampling its 400 Hz output at 100 Hz. */
    esp_err_t err = update_register(REG_GYRO_CONFIG1, 0x07, 0x06);
    if (err != ESP_OK) return err;
    /* Enable data-ready as in the board example. Poll its read-to-clear
     * status; a disconnected or reset sensor must not refresh the timestamp. */
    err = update_register(REG_INT_SOURCE0, 0x08, 0x08);
    if (err != ESP_OK) return err;

    heading_calibration_t cal = {0};
    int64_t last_us = esp_timer_get_time();
    double yaw = 0.0;
    float last_rate = 0.0f;
    while (true) {
        vTaskDelay(pdMS_TO_TICKS(HEADING_SAMPLE_MS));
        imu_sample_t sample;
        const bool calibrating = cal.count < CALIBRATION_SAMPLES;
        err = read_heading_sample(&sample, calibrating);
        const int64_t now_us = esp_timer_get_time();
        const int64_t dt_us = now_us - last_us;
        if (dt_us > HEADING_MAX_GAP_US) return err == ESP_OK ? ESP_ERR_TIMEOUT : err;
        if (err != ESP_OK) continue;
        /* A missed poll does not reset the command reference. Integrate only
         * between valid rate measurements, over their real time interval. */
        last_us = now_us;
        if (calibrating) {
            if (dt_us > 3 * HEADING_SAMPLE_MS * 1000) cal = (heading_calibration_t){0};
            if (!collect_stationary_sample(&cal, &sample)) continue;
            ESP_LOGI(TAG, "Heading ready after stationary bias calibration");
        }
        const float rate = (dot3(sample.gyro_dps, cal.up) - dot3(cal.bias_dps, cal.up))
                           * RAD_PER_DEG;
        yaw += 0.5 * (last_rate + rate) * dt_us * 1.e-6;
        last_rate = rate;
        portENTER_CRITICAL(&s_heading_lock);
        s_yaw_rad = yaw;
        s_rate_rad_s = rate;
        s_heading_time_us = now_us;
        portEXIT_CRITICAL(&s_heading_lock);
    }
}

static void heading_task(void *arg)
{
    while (true) {
        esp_err_t err = imu_init();
        if (err == ESP_OK) err = track_heading();
        portENTER_CRITICAL(&s_heading_lock);
        s_heading_time_us = 0;
        s_heading_last_error = err;
        ++s_heading_epoch;
        portEXIT_CRITICAL(&s_heading_lock);
        ESP_LOGW(TAG, "Heading unavailable (%s); retrying calibration", esp_err_to_name(err));
        s_initialized = false;
        if (s_device != NULL) {
            i2c_master_bus_rm_device(s_device);
            s_device = NULL;
        }
        vTaskDelay(pdMS_TO_TICKS(2000));
    }
}

esp_err_t imu_heading_start(void)
{
    portENTER_CRITICAL(&s_heading_lock);
    const bool started = s_heading_started;
    s_heading_started = true;
    portEXIT_CRITICAL(&s_heading_lock);
    if (started) return ESP_OK;
    if (xTaskCreate(heading_task, "imu_heading", 4096, NULL, 6, NULL) == pdPASS) return ESP_OK;
    portENTER_CRITICAL(&s_heading_lock);
    s_heading_started = false;
    s_heading_last_error = ESP_ERR_NO_MEM;
    portEXIT_CRITICAL(&s_heading_lock);
    return ESP_ERR_NO_MEM;
}

esp_err_t imu_heading_last_error(void)
{
    portENTER_CRITICAL(&s_heading_lock);
    const esp_err_t err = s_heading_last_error;
    portEXIT_CRITICAL(&s_heading_lock);
    return err;
}

bool imu_heading_read_with_age(double *yaw_rad, float *rate_rad_s, uint32_t *epoch, int64_t *age_us)
{
    if (yaw_rad == NULL || rate_rad_s == NULL || epoch == NULL || age_us == NULL) return false;
    portENTER_CRITICAL(&s_heading_lock);
    const int64_t time_us = s_heading_time_us;
    *yaw_rad = s_yaw_rad;
    *rate_rad_s = s_rate_rad_s;
    *epoch = s_heading_epoch;
    portEXIT_CRITICAL(&s_heading_lock);
    *age_us = time_us > 0 ? esp_timer_get_time() - time_us : INT64_MAX;
    return *age_us <= HEADING_MAX_GAP_US;
}

bool imu_heading_read(double *yaw_rad, float *rate_rad_s, uint32_t *epoch)
{
    int64_t age_us;
    return imu_heading_read_with_age(yaw_rad, rate_rad_s, epoch, &age_us);
}

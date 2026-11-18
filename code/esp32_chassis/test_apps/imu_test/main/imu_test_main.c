#include <inttypes.h>

#include "esp_err.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "imu.h"

#define REPORT_INTERVAL_MS 200

static const char *TAG = "imu_test";

void app_main(void)
{
    esp_err_t err = imu_init();
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "IMU initialization failed (%s). No motor/servo outputs are used.",
                 esp_err_to_name(err));
        return;
    }

    while (true) {
        imu_sample_t sample;
        err = imu_read(&sample);
        if (err != ESP_OK) {
            ESP_LOGE(TAG, "Sensor read failed: %s", esp_err_to_name(err));
        } else {
            ESP_LOGI(TAG,
                     "accel[g]=(% .3f,% .3f,% .3f) gyro[dps]=(% .2f,% .2f,% .2f) raw=(%" PRId16 ",%" PRId16 ",%" PRId16 "; %" PRId16 ",%" PRId16 ",%" PRId16 ")",
                     sample.accel_g[0], sample.accel_g[1], sample.accel_g[2],
                     sample.gyro_dps[0], sample.gyro_dps[1], sample.gyro_dps[2],
                     sample.accel_raw[0], sample.accel_raw[1], sample.accel_raw[2],
                     sample.gyro_raw[0], sample.gyro_raw[1], sample.gyro_raw[2]);
        }
        vTaskDelay(pdMS_TO_TICKS(REPORT_INTERVAL_MS));
    }
}

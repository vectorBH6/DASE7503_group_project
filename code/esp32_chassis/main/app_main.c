#include "esp_log.h"

#include "board_pins.h"
#include "chassis_control.h"

static const char *TAG = "chassis_main";

void app_main(void)
{
    ESP_LOGI(TAG, "Starting %s firmware", BOARD_MODEL);
    ESP_LOGI(TAG, "Target: ESP32-S3; hardware revision: %s", BOARD_REVISION);
    const esp_err_t err = chassis_control_init(NULL);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "Chassis control initialization failed: %s", esp_err_to_name(err));
        return;
    }
    ESP_LOGI(TAG, "Chassis control ready (M1 RL, M2 RR, M3 FL, M4 FR).");
    ESP_LOGW(TAG, "Wheel-center spacing and encoder/motor polarity must be calibrated before motion tests.");
}


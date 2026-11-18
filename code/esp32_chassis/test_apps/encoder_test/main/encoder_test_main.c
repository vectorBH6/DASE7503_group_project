#include <inttypes.h>

#include "encoder.h"
#include "esp_err.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#define REPORT_INTERVAL_MS 500

static const char *TAG = "encoder_test";

void app_main(void)
{
    ESP_ERROR_CHECK(encoder_init());
    ESP_LOGI(TAG, "Four quadrature encoders active; motor outputs are not configured.");
    ESP_LOGI(TAG, "Rotate one wheel at a time. Count sign and wheel scaling are uncalibrated.");
    ESP_LOGI(TAG, "M1 GPIO 6/7, M2 GPIO 47/48, M3 GPIO 11/12, M4 GPIO 1/2.");

    while (true) {
        int32_t counts[ENCODER_COUNT] = {0};
        ESP_ERROR_CHECK(encoder_get_counts(counts));
        ESP_LOGI(TAG, "counts M1=%" PRId32 " M2=%" PRId32 " M3=%" PRId32 " M4=%" PRId32,
                 counts[0], counts[1], counts[2], counts[3]);
        vTaskDelay(pdMS_TO_TICKS(REPORT_INTERVAL_MS));
    }
}

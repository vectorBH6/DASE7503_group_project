#include <inttypes.h>

#include "esp_chip_info.h"
#include "esp_flash.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "esp_system.h"

static const char *TAG = "board_info";

void app_main(void)
{
    esp_chip_info_t chip_info = {0};
    uint32_t flash_size = 0;

    esp_chip_info(&chip_info);
    ESP_LOGI(TAG, "ESP-IDF version: %s", esp_get_idf_version());
    ESP_LOGI(TAG, "Chip model: %d", (int)chip_info.model);
    ESP_LOGI(TAG, "Chip revision: %u.%u",
             (unsigned)(chip_info.revision / 100),
             (unsigned)(chip_info.revision % 100));
    ESP_LOGI(TAG, "CPU cores: %u", (unsigned)chip_info.cores);

    if (esp_flash_get_size(NULL, &flash_size) == ESP_OK) {
        ESP_LOGI(TAG, "Detected flash: %" PRIu32 " bytes (%" PRIu32 " MiB)",
                 flash_size, flash_size / (1024U * 1024U));
    } else {
        ESP_LOGE(TAG, "Could not read flash size");
    }

    const size_t psram_total = heap_caps_get_total_size(MALLOC_CAP_SPIRAM);
    const size_t psram_free = heap_caps_get_free_size(MALLOC_CAP_SPIRAM);
    if (psram_total > 0) {
        ESP_LOGI(TAG, "Detected PSRAM: %u bytes total, %u bytes free",
                 (unsigned)psram_total, (unsigned)psram_free);
    } else {
        ESP_LOGI(TAG, "No initialized PSRAM heap detected; this does not prove the module has no PSRAM");
    }

    ESP_LOGI(TAG, "Board: Yahboom YB-ECT01-V2.0; target: ESP32-S3");
    ESP_LOGI(TAG, "Board-info complete. This app does not enable motor outputs.");
}


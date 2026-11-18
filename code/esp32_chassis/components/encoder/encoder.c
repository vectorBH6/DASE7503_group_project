#include "encoder.h"

#include <stdbool.h>

#include "board_pins.h"
#include "driver/pulse_cnt.h"

#define ENCODER_HIGH_LIMIT 30000
#define ENCODER_LOW_LIMIT (-30000)
#define ENCODER_GLITCH_FILTER_NS 1000

typedef struct {
    gpio_num_t phase_a_gpio;
    gpio_num_t phase_b_gpio;
    pcnt_unit_handle_t unit;
    pcnt_channel_handle_t phase_a_channel;
    pcnt_channel_handle_t phase_b_channel;
} encoder_hw_t;

static encoder_hw_t s_encoders[ENCODER_COUNT] = {
    {.phase_a_gpio = BOARD_M1_ENCODER_A_GPIO, .phase_b_gpio = BOARD_M1_ENCODER_B_GPIO},
    {.phase_a_gpio = BOARD_M2_ENCODER_A_GPIO, .phase_b_gpio = BOARD_M2_ENCODER_B_GPIO},
    {.phase_a_gpio = BOARD_M3_ENCODER_A_GPIO, .phase_b_gpio = BOARD_M3_ENCODER_B_GPIO},
    {.phase_a_gpio = BOARD_M4_ENCODER_A_GPIO, .phase_b_gpio = BOARD_M4_ENCODER_B_GPIO},
};

static bool s_initialized;

static esp_err_t configure_encoder(encoder_hw_t *encoder)
{
    const pcnt_unit_config_t unit_config = {
        .high_limit = ENCODER_HIGH_LIMIT,
        .low_limit = ENCODER_LOW_LIMIT,
        .flags.accum_count = true,
    };
    esp_err_t err = pcnt_new_unit(&unit_config, &encoder->unit);
    if (err != ESP_OK) return err;

    const pcnt_glitch_filter_config_t filter_config = {.max_glitch_ns = ENCODER_GLITCH_FILTER_NS};
    err = pcnt_unit_set_glitch_filter(encoder->unit, &filter_config);
    if (err != ESP_OK) return err;

    const pcnt_chan_config_t phase_a_config = {
        .edge_gpio_num = encoder->phase_a_gpio,
        .level_gpio_num = encoder->phase_b_gpio,
    };
    err = pcnt_new_channel(encoder->unit, &phase_a_config, &encoder->phase_a_channel);
    if (err != ESP_OK) return err;

    const pcnt_chan_config_t phase_b_config = {
        .edge_gpio_num = encoder->phase_b_gpio,
        .level_gpio_num = encoder->phase_a_gpio,
    };
    err = pcnt_new_channel(encoder->unit, &phase_b_config, &encoder->phase_b_channel);
    if (err != ESP_OK) return err;

    err = pcnt_channel_set_edge_action(encoder->phase_a_channel,
                                       PCNT_CHANNEL_EDGE_ACTION_DECREASE,
                                       PCNT_CHANNEL_EDGE_ACTION_INCREASE);
    if (err != ESP_OK) return err;
    err = pcnt_channel_set_level_action(encoder->phase_a_channel,
                                        PCNT_CHANNEL_LEVEL_ACTION_KEEP,
                                        PCNT_CHANNEL_LEVEL_ACTION_INVERSE);
    if (err != ESP_OK) return err;
    err = pcnt_channel_set_edge_action(encoder->phase_b_channel,
                                       PCNT_CHANNEL_EDGE_ACTION_INCREASE,
                                       PCNT_CHANNEL_EDGE_ACTION_DECREASE);
    if (err != ESP_OK) return err;
    err = pcnt_channel_set_level_action(encoder->phase_b_channel,
                                        PCNT_CHANNEL_LEVEL_ACTION_KEEP,
                                        PCNT_CHANNEL_LEVEL_ACTION_INVERSE);
    if (err != ESP_OK) return err;

    err = pcnt_unit_add_watch_point(encoder->unit, ENCODER_HIGH_LIMIT);
    if (err != ESP_OK) return err;
    err = pcnt_unit_add_watch_point(encoder->unit, ENCODER_LOW_LIMIT);
    if (err != ESP_OK) return err;
    err = pcnt_unit_enable(encoder->unit);
    if (err != ESP_OK) return err;
    err = pcnt_unit_clear_count(encoder->unit);
    if (err != ESP_OK) return err;
    return pcnt_unit_start(encoder->unit);
}

esp_err_t encoder_init(void)
{
    if (s_initialized) return ESP_OK;
    for (int i = 0; i < ENCODER_COUNT; ++i) {
        esp_err_t err = configure_encoder(&s_encoders[i]);
        if (err != ESP_OK) return err;
    }
    s_initialized = true;
    return ESP_OK;
}

esp_err_t encoder_get_count(encoder_id_t encoder, int32_t *count)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    if (encoder < 0 || encoder >= ENCODER_COUNT || count == NULL) return ESP_ERR_INVALID_ARG;
    int raw_count = 0;
    esp_err_t err = pcnt_unit_get_count(s_encoders[encoder].unit, &raw_count);
    if (err == ESP_OK) *count = (int32_t)raw_count;
    return err;
}

esp_err_t encoder_get_counts(int32_t counts[ENCODER_COUNT])
{
    if (counts == NULL) return ESP_ERR_INVALID_ARG;
    for (int i = 0; i < ENCODER_COUNT; ++i) {
        esp_err_t err = encoder_get_count((encoder_id_t)i, &counts[i]);
        if (err != ESP_OK) return err;
    }
    return ESP_OK;
}

esp_err_t encoder_clear(encoder_id_t encoder)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    if (encoder < 0 || encoder >= ENCODER_COUNT) return ESP_ERR_INVALID_ARG;
    return pcnt_unit_clear_count(s_encoders[encoder].unit);
}

esp_err_t encoder_clear_all(void)
{
    for (int i = 0; i < ENCODER_COUNT; ++i) {
        esp_err_t err = encoder_clear((encoder_id_t)i);
        if (err != ESP_OK) return err;
    }
    return ESP_OK;
}

idf_component_register(
    SRCS "imu.c"
    INCLUDE_DIRS "include"
    REQUIRES board_config esp_driver_i2c
    PRIV_REQUIRES esp_timer
)

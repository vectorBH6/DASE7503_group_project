idf_component_register(
    SRCS "pwm_motor.c"
    INCLUDE_DIRS "include"
    REQUIRES board_config esp_driver_ledc
)

idf_component_register(
    SRCS "servo.c"
    INCLUDE_DIRS "include"
    REQUIRES board_config esp_driver_mcpwm freertos
)

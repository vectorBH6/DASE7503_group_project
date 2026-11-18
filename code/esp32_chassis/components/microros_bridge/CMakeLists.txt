idf_component_register(
    SRCS "microros_bridge.c"
    INCLUDE_DIRS "include"
    REQUIRES board_config esp_driver_uart micro_ros_espidf_component
)

idf_component_register(
    SRCS "microros_serial_test_main.c"
    INCLUDE_DIRS "."
    REQUIRES microros_bridge micro_ros_espidf_component
)

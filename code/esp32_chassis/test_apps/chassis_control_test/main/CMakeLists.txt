idf_component_register(
    SRCS "chassis_control_test_main.c"
    INCLUDE_DIRS "."
    REQUIRES chassis_control log freertos
)

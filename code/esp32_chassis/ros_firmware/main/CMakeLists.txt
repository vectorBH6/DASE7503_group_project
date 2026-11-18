idf_component_register(
    SRCS "app_main.c"
    INCLUDE_DIRS "."
    REQUIRES board_config chassis_control servo microros_bridge
             micro_ros_espidf_component
)

idf_component_register(
    SRCS "app_main.c"
    INCLUDE_DIRS "."
    REQUIRES board_config chassis_control imu servo microros_bridge log
             micro_ros_espidf_component
)

cmake_minimum_required(VERSION 3.16)

set(SDKCONFIG_DEFAULTS "${CMAKE_CURRENT_LIST_DIR}/../../sdkconfig.defaults")
set(EXTRA_COMPONENT_DIRS
    "${CMAKE_CURRENT_LIST_DIR}/../../components/board_config"
    "${CMAKE_CURRENT_LIST_DIR}/../../components/encoder"
    "${CMAKE_CURRENT_LIST_DIR}/../../components/imu"
    "${CMAKE_CURRENT_LIST_DIR}/../../components/pwm_motor"
    "${CMAKE_CURRENT_LIST_DIR}/../../components/chassis_control"
)
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(chassis_control_test)

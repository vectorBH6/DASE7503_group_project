cmake_minimum_required(VERSION 3.16)

set(SDKCONFIG_DEFAULTS "${CMAKE_CURRENT_LIST_DIR}/../../sdkconfig.defaults")
set(EXTRA_COMPONENT_DIRS
    "${CMAKE_CURRENT_LIST_DIR}/../../components/board_config"
    "${CMAKE_CURRENT_LIST_DIR}/../../components/pwm_motor"
)
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(motor_smoke_test)

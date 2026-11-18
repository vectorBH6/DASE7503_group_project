cmake_minimum_required(VERSION 3.16)

# Explicit production component allowlist; add hardware only when initialized
# and integrated by main.
set(COMPONENTS main board_config encoder pwm_motor chassis_control)

include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(esp32_chassis)


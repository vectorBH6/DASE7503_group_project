# Distributed under the OSI-approved BSD 3-Clause License.  See accompanying
# file Copyright.txt or https://cmake.org/licensing for details.

cmake_minimum_required(VERSION 3.5)

file(MAKE_DIRECTORY
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/src/micro-CDR"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/microcdr"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/microcdr/ucdr-prefix"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/microcdr/ucdr-prefix/tmp"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/microcdr/ucdr-prefix/src/ucdr-stamp"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/microcdr/ucdr-prefix/src"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/microcdr/ucdr-prefix/src/ucdr-stamp"
)

set(configSubDirs )
foreach(subDir IN LISTS configSubDirs)
    file(MAKE_DIRECTORY "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/microcdr/ucdr-prefix/src/ucdr-stamp/${subDir}")
endforeach()
if(cfgdir)
  file(MAKE_DIRECTORY "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/microcdr/ucdr-prefix/src/ucdr-stamp${cfgdir}") # cfgdir has leading slash
endif()

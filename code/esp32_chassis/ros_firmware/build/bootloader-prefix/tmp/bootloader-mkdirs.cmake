# Distributed under the OSI-approved BSD 3-Clause License.  See accompanying
# file Copyright.txt or https://cmake.org/licensing for details.

cmake_minimum_required(VERSION 3.5)

file(MAKE_DIRECTORY
  "/home/v123456/esp/esp-idf-v5.5.5/components/bootloader/subproject"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/ros_firmware/build/bootloader"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/ros_firmware/build/bootloader-prefix"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/ros_firmware/build/bootloader-prefix/tmp"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/ros_firmware/build/bootloader-prefix/src/bootloader-stamp"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/ros_firmware/build/bootloader-prefix/src"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/ros_firmware/build/bootloader-prefix/src/bootloader-stamp"
)

set(configSubDirs )
foreach(subDir IN LISTS configSubDirs)
    file(MAKE_DIRECTORY "/home/v123456/DASE7503_group_project/code/esp32_chassis/ros_firmware/build/bootloader-prefix/src/bootloader-stamp/${subDir}")
endforeach()
if(cfgdir)
  file(MAKE_DIRECTORY "/home/v123456/DASE7503_group_project/code/esp32_chassis/ros_firmware/build/bootloader-prefix/src/bootloader-stamp${cfgdir}") # cfgdir has leading slash
endif()

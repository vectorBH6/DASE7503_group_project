# Distributed under the OSI-approved BSD 3-Clause License.  See accompanying
# file Copyright.txt or https://cmake.org/licensing for details.

cmake_minimum_required(VERSION 3.5)

file(MAKE_DIRECTORY
  "/tmp/codex-esp-idf-v5.5.5/components/bootloader/subproject"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/build_s3/bootloader"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/build_s3/bootloader-prefix"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/build_s3/bootloader-prefix/tmp"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/build_s3/bootloader-prefix/src/bootloader-stamp"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/build_s3/bootloader-prefix/src"
  "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/build_s3/bootloader-prefix/src/bootloader-stamp"
)

set(configSubDirs )
foreach(subDir IN LISTS configSubDirs)
    file(MAKE_DIRECTORY "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/build_s3/bootloader-prefix/src/bootloader-stamp/${subDir}")
endforeach()
if(cfgdir)
  file(MAKE_DIRECTORY "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/build_s3/bootloader-prefix/src/bootloader-stamp${cfgdir}") # cfgdir has leading slash
endif()

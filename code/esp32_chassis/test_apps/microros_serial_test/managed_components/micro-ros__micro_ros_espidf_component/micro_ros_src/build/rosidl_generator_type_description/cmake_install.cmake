# Install script for directory: /home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/src/rosidl/rosidl_generator_type_description

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/install")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "Release")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "1")
endif()

# Set default install directory permissions.
if(NOT DEFINED CMAKE_OBJDUMP)
  set(CMAKE_OBJDUMP "/tmp/codex-espressif-tools/tools/xtensa-esp-elf/esp-14.2.0_20260121/xtensa-esp-elf/bin/xtensa-esp32-elf-objdump")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/rosidl_generator_packages" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_index/share/ament_index/resource_index/rosidl_generator_packages/rosidl_generator_type_description")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description/environment" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_environment_hooks/pythonpath.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description/environment" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_environment_hooks/pythonpath.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/python3.12/site-packages/rosidl_generator_type_description-4.6.9-py3.12.egg-info" TYPE DIRECTORY FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_python/rosidl_generator_type_description/rosidl_generator_type_description.egg-info/")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/python3.12/site-packages/rosidl_generator_type_description" TYPE DIRECTORY FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/src/rosidl/rosidl_generator_type_description/rosidl_generator_type_description/" REGEX "/[^/]*\\.pyc$" EXCLUDE REGEX "/\\_\\_pycache\\_\\_$" EXCLUDE)
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  execute_process(
        COMMAND
        "/tmp/codex-espressif-tools/python_env/idf5.5_py3.12_env/bin/python3" "-m" "compileall"
        "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/install/lib/python3.12/site-packages/rosidl_generator_type_description"
      )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/package_run_dependencies" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_index/share/ament_index/resource_index/package_run_dependencies/rosidl_generator_type_description")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/parent_prefix_path" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_index/share/ament_index/resource_index/parent_prefix_path/rosidl_generator_type_description")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description/environment" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_dev/install/ament_cmake_core/share/ament_cmake_core/cmake/environment_hooks/environment/ament_prefix_path.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description/environment" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_environment_hooks/ament_prefix_path.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description/environment" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_dev/install/ament_cmake_core/share/ament_cmake_core/cmake/environment_hooks/environment/path.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description/environment" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_environment_hooks/path.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_environment_hooks/local_setup.bash")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_environment_hooks/local_setup.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_environment_hooks/local_setup.zsh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_environment_hooks/local_setup.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_environment_hooks/package.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/packages" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_index/share/ament_index/resource_index/packages/rosidl_generator_type_description")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description/cmake" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_core/rosidl_generator_type_description-extras.cmake")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description/cmake" TYPE FILE FILES
    "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_core/rosidl_generator_type_descriptionConfig.cmake"
    "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/ament_cmake_core/rosidl_generator_type_descriptionConfig-version.cmake"
    )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description" TYPE FILE FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/src/rosidl/rosidl_generator_type_description/package.xml")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/rosidl_generator_type_description" TYPE PROGRAM FILES "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/src/rosidl/rosidl_generator_type_description/bin/rosidl_generator_type_description")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/rosidl_generator_type_description" TYPE DIRECTORY FILES
    "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/src/rosidl/rosidl_generator_type_description/cmake"
    "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/src/rosidl/rosidl_generator_type_description/resource"
    )
endif()

if(CMAKE_INSTALL_COMPONENT)
  set(CMAKE_INSTALL_MANIFEST "install_manifest_${CMAKE_INSTALL_COMPONENT}.txt")
else()
  set(CMAKE_INSTALL_MANIFEST "install_manifest.txt")
endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
file(WRITE "/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_src/build/rosidl_generator_type_description/${CMAKE_INSTALL_MANIFEST}"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")

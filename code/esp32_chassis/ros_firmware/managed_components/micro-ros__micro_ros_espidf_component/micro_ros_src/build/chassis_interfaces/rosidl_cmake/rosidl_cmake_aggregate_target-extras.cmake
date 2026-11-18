# generated from rosidl_cmake/cmake/rosidl_cmake_aggregate_target-extras.cmake.in

# Create a convenience aggregate target chassis_interfaces::chassis_interfaces
# that links all generated interface targets, so downstream packages can use
# a single modern CMake target name instead of ${chassis_interfaces_TARGETS}.
if(chassis_interfaces_TARGETS AND NOT TARGET chassis_interfaces::chassis_interfaces)
  add_library(chassis_interfaces::chassis_interfaces INTERFACE IMPORTED)
  set_target_properties(chassis_interfaces::chassis_interfaces PROPERTIES
    INTERFACE_LINK_LIBRARIES "${chassis_interfaces_TARGETS}")
endif()

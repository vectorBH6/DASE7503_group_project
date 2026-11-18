cmake_minimum_required(VERSION 3.8)
project(chassis_interfaces)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/RelativeMove.msg"
  "msg/ChassisStatus.msg"
  "msg/ServoCommand.msg"
  "msg/ServoStatus.msg"
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()

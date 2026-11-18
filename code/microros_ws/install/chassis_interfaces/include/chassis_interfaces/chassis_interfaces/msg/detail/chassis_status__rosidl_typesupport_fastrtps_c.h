// generated from rosidl_typesupport_fastrtps_c/resource/idl__rosidl_typesupport_fastrtps_c.h.em
// with input from chassis_interfaces:msg/ChassisStatus.idl
// generated code does not contain a copyright notice
#ifndef CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__ROSIDL_TYPESUPPORT_FASTRTPS_C_H_
#define CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__ROSIDL_TYPESUPPORT_FASTRTPS_C_H_


#include <stddef.h>
#include "rosidl_runtime_c/message_type_support_struct.h"
#include "rosidl_typesupport_interface/macros.h"
#include "chassis_interfaces/msg/rosidl_typesupport_fastrtps_c__visibility_control.h"
#include "chassis_interfaces/msg/detail/chassis_status__struct.h"
#include "fastcdr/Cdr.h"

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_serialize_chassis_interfaces__msg__ChassisStatus(
  const chassis_interfaces__msg__ChassisStatus * ros_message,
  eprosima::fastcdr::Cdr & cdr);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_deserialize_chassis_interfaces__msg__ChassisStatus(
  eprosima::fastcdr::Cdr &,
  chassis_interfaces__msg__ChassisStatus * ros_message);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t get_serialized_size_chassis_interfaces__msg__ChassisStatus(
  const void * untyped_ros_message,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t max_serialized_size_chassis_interfaces__msg__ChassisStatus(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_serialize_key_chassis_interfaces__msg__ChassisStatus(
  const chassis_interfaces__msg__ChassisStatus * ros_message,
  eprosima::fastcdr::Cdr & cdr);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t get_serialized_size_key_chassis_interfaces__msg__ChassisStatus(
  const void * untyped_ros_message,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t max_serialized_size_key_chassis_interfaces__msg__ChassisStatus(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, chassis_interfaces, msg, ChassisStatus)();

#ifdef __cplusplus
}
#endif

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__ROSIDL_TYPESUPPORT_FASTRTPS_C_H_

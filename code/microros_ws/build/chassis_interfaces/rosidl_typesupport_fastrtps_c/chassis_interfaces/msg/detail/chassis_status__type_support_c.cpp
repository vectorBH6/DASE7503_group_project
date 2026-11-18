// generated from rosidl_typesupport_fastrtps_c/resource/idl__type_support_c.cpp.em
// with input from chassis_interfaces:msg/ChassisStatus.idl
// generated code does not contain a copyright notice
#include "chassis_interfaces/msg/detail/chassis_status__rosidl_typesupport_fastrtps_c.h"


#include <cassert>
#include <cstddef>
#include <limits>
#include <string>
#include "rosidl_typesupport_fastrtps_c/identifier.h"
#include "rosidl_typesupport_fastrtps_c/serialization_helpers.hpp"
#include "rosidl_typesupport_fastrtps_c/wstring_conversion.hpp"
#include "rosidl_typesupport_fastrtps_cpp/message_type_support.h"
#include "chassis_interfaces/msg/rosidl_typesupport_fastrtps_c__visibility_control.h"
#include "chassis_interfaces/msg/detail/chassis_status__struct.h"
#include "chassis_interfaces/msg/detail/chassis_status__functions.h"
#include "fastcdr/Cdr.h"

#ifndef _WIN32
# pragma GCC diagnostic push
# pragma GCC diagnostic ignored "-Wunused-parameter"
# ifdef __clang__
#  pragma clang diagnostic ignored "-Wdeprecated-register"
#  pragma clang diagnostic ignored "-Wreturn-type-c-linkage"
# endif
#endif
#ifndef _WIN32
# pragma GCC diagnostic pop
#endif

// includes and forward declarations of message dependencies and their conversion functions

#if defined(__cplusplus)
extern "C"
{
#endif


// forward declare type support functions


using _ChassisStatus__ros_msg_type = chassis_interfaces__msg__ChassisStatus;


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_serialize_chassis_interfaces__msg__ChassisStatus(
  const chassis_interfaces__msg__ChassisStatus * ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Field name: last_command_id
  {
    cdr << ros_message->last_command_id;
  }

  // Field name: last_command_result
  {
    cdr << ros_message->last_command_result;
  }

  // Field name: last_command_error
  {
    cdr << ros_message->last_command_error;
  }

  // Field name: action_id
  {
    cdr << ros_message->action_id;
  }

  // Field name: action_state
  {
    cdr << ros_message->action_state;
  }

  // Field name: fault
  {
    cdr << ros_message->fault;
  }

  // Field name: emergency_stopped
  {
    cdr << (ros_message->emergency_stopped ? true : false);
  }

  // Field name: remaining_x_m
  {
    cdr << ros_message->remaining_x_m;
  }

  // Field name: remaining_y_m
  {
    cdr << ros_message->remaining_y_m;
  }

  // Field name: remaining_yaw_rad
  {
    cdr << ros_message->remaining_yaw_rad;
  }

  // Field name: x_m
  {
    cdr << ros_message->x_m;
  }

  // Field name: y_m
  {
    cdr << ros_message->y_m;
  }

  // Field name: yaw_rad
  {
    cdr << ros_message->yaw_rad;
  }

  // Field name: vx_mps
  {
    cdr << ros_message->vx_mps;
  }

  // Field name: vy_mps
  {
    cdr << ros_message->vy_mps;
  }

  // Field name: wz_rad_s
  {
    cdr << ros_message->wz_rad_s;
  }

  // Field name: wheel_target_mps
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_target_mps;
    cdr.serialize_array(array_ptr, size);
  }

  // Field name: wheel_measured_mps
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_measured_mps;
    cdr.serialize_array(array_ptr, size);
  }

  // Field name: wheel_duty
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_duty;
    cdr.serialize_array(array_ptr, size);
  }

  // Field name: wheel_encoder_count
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_encoder_count;
    cdr.serialize_array(array_ptr, size);
  }

  return true;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_deserialize_chassis_interfaces__msg__ChassisStatus(
  eprosima::fastcdr::Cdr & cdr,
  chassis_interfaces__msg__ChassisStatus * ros_message)
{
  // Field name: last_command_id
  {
    cdr >> ros_message->last_command_id;
  }

  // Field name: last_command_result
  {
    cdr >> ros_message->last_command_result;
  }

  // Field name: last_command_error
  {
    cdr >> ros_message->last_command_error;
  }

  // Field name: action_id
  {
    cdr >> ros_message->action_id;
  }

  // Field name: action_state
  {
    cdr >> ros_message->action_state;
  }

  // Field name: fault
  {
    cdr >> ros_message->fault;
  }

  // Field name: emergency_stopped
  {
    uint8_t tmp;
    cdr >> tmp;
    ros_message->emergency_stopped = tmp ? true : false;
  }

  // Field name: remaining_x_m
  {
    cdr >> ros_message->remaining_x_m;
  }

  // Field name: remaining_y_m
  {
    cdr >> ros_message->remaining_y_m;
  }

  // Field name: remaining_yaw_rad
  {
    cdr >> ros_message->remaining_yaw_rad;
  }

  // Field name: x_m
  {
    cdr >> ros_message->x_m;
  }

  // Field name: y_m
  {
    cdr >> ros_message->y_m;
  }

  // Field name: yaw_rad
  {
    cdr >> ros_message->yaw_rad;
  }

  // Field name: vx_mps
  {
    cdr >> ros_message->vx_mps;
  }

  // Field name: vy_mps
  {
    cdr >> ros_message->vy_mps;
  }

  // Field name: wz_rad_s
  {
    cdr >> ros_message->wz_rad_s;
  }

  // Field name: wheel_target_mps
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_target_mps;
    cdr.deserialize_array(array_ptr, size);
  }

  // Field name: wheel_measured_mps
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_measured_mps;
    cdr.deserialize_array(array_ptr, size);
  }

  // Field name: wheel_duty
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_duty;
    cdr.deserialize_array(array_ptr, size);
  }

  // Field name: wheel_encoder_count
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_encoder_count;
    cdr.deserialize_array(array_ptr, size);
  }

  return true;
}  // NOLINT(readability/fn_size)


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t get_serialized_size_chassis_interfaces__msg__ChassisStatus(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _ChassisStatus__ros_msg_type * ros_message = static_cast<const _ChassisStatus__ros_msg_type *>(untyped_ros_message);
  (void)ros_message;
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // Field name: last_command_id
  {
    size_t item_size = sizeof(ros_message->last_command_id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: last_command_result
  {
    size_t item_size = sizeof(ros_message->last_command_result);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: last_command_error
  {
    size_t item_size = sizeof(ros_message->last_command_error);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: action_id
  {
    size_t item_size = sizeof(ros_message->action_id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: action_state
  {
    size_t item_size = sizeof(ros_message->action_state);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: fault
  {
    size_t item_size = sizeof(ros_message->fault);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: emergency_stopped
  {
    size_t item_size = sizeof(ros_message->emergency_stopped);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: remaining_x_m
  {
    size_t item_size = sizeof(ros_message->remaining_x_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: remaining_y_m
  {
    size_t item_size = sizeof(ros_message->remaining_y_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: remaining_yaw_rad
  {
    size_t item_size = sizeof(ros_message->remaining_yaw_rad);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: x_m
  {
    size_t item_size = sizeof(ros_message->x_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: y_m
  {
    size_t item_size = sizeof(ros_message->y_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: yaw_rad
  {
    size_t item_size = sizeof(ros_message->yaw_rad);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: vx_mps
  {
    size_t item_size = sizeof(ros_message->vx_mps);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: vy_mps
  {
    size_t item_size = sizeof(ros_message->vy_mps);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: wz_rad_s
  {
    size_t item_size = sizeof(ros_message->wz_rad_s);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: wheel_target_mps
  {
    size_t array_size = 4;
    auto array_ptr = ros_message->wheel_target_mps;
    (void)array_ptr;
    size_t item_size = sizeof(array_ptr[0]);
    current_alignment += array_size * item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: wheel_measured_mps
  {
    size_t array_size = 4;
    auto array_ptr = ros_message->wheel_measured_mps;
    (void)array_ptr;
    size_t item_size = sizeof(array_ptr[0]);
    current_alignment += array_size * item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: wheel_duty
  {
    size_t array_size = 4;
    auto array_ptr = ros_message->wheel_duty;
    (void)array_ptr;
    size_t item_size = sizeof(array_ptr[0]);
    current_alignment += array_size * item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: wheel_encoder_count
  {
    size_t array_size = 4;
    auto array_ptr = ros_message->wheel_encoder_count;
    (void)array_ptr;
    size_t item_size = sizeof(array_ptr[0]);
    current_alignment += array_size * item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t max_serialized_size_chassis_interfaces__msg__ChassisStatus(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment)
{
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  size_t last_member_size = 0;
  (void)last_member_size;
  (void)padding;
  (void)wchar_size;

  full_bounded = true;
  is_plain = true;

  // Field name: last_command_id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: last_command_result
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: last_command_error
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: action_id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: action_state
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: fault
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: emergency_stopped
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: remaining_x_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: remaining_y_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: remaining_yaw_rad
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: x_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: y_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: yaw_rad
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: vx_mps
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: vy_mps
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: wz_rad_s
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: wheel_target_mps
  {
    size_t array_size = 4;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: wheel_measured_mps
  {
    size_t array_size = 4;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: wheel_duty
  {
    size_t array_size = 4;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: wheel_encoder_count
  {
    size_t array_size = 4;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }


  size_t ret_val = current_alignment - initial_alignment;
  if (is_plain) {
    // All members are plain, and type is not empty.
    // We still need to check that the in-memory alignment
    // is the same as the CDR mandated alignment.
    using DataType = chassis_interfaces__msg__ChassisStatus;
    is_plain =
      (
      offsetof(DataType, wheel_encoder_count) +
      last_member_size
      ) == ret_val;
  }
  return ret_val;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_serialize_key_chassis_interfaces__msg__ChassisStatus(
  const chassis_interfaces__msg__ChassisStatus * ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Field name: last_command_id
  {
    cdr << ros_message->last_command_id;
  }

  // Field name: last_command_result
  {
    cdr << ros_message->last_command_result;
  }

  // Field name: last_command_error
  {
    cdr << ros_message->last_command_error;
  }

  // Field name: action_id
  {
    cdr << ros_message->action_id;
  }

  // Field name: action_state
  {
    cdr << ros_message->action_state;
  }

  // Field name: fault
  {
    cdr << ros_message->fault;
  }

  // Field name: emergency_stopped
  {
    cdr << (ros_message->emergency_stopped ? true : false);
  }

  // Field name: remaining_x_m
  {
    cdr << ros_message->remaining_x_m;
  }

  // Field name: remaining_y_m
  {
    cdr << ros_message->remaining_y_m;
  }

  // Field name: remaining_yaw_rad
  {
    cdr << ros_message->remaining_yaw_rad;
  }

  // Field name: x_m
  {
    cdr << ros_message->x_m;
  }

  // Field name: y_m
  {
    cdr << ros_message->y_m;
  }

  // Field name: yaw_rad
  {
    cdr << ros_message->yaw_rad;
  }

  // Field name: vx_mps
  {
    cdr << ros_message->vx_mps;
  }

  // Field name: vy_mps
  {
    cdr << ros_message->vy_mps;
  }

  // Field name: wz_rad_s
  {
    cdr << ros_message->wz_rad_s;
  }

  // Field name: wheel_target_mps
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_target_mps;
    cdr.serialize_array(array_ptr, size);
  }

  // Field name: wheel_measured_mps
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_measured_mps;
    cdr.serialize_array(array_ptr, size);
  }

  // Field name: wheel_duty
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_duty;
    cdr.serialize_array(array_ptr, size);
  }

  // Field name: wheel_encoder_count
  {
    size_t size = 4;
    auto array_ptr = ros_message->wheel_encoder_count;
    cdr.serialize_array(array_ptr, size);
  }

  return true;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t get_serialized_size_key_chassis_interfaces__msg__ChassisStatus(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _ChassisStatus__ros_msg_type * ros_message = static_cast<const _ChassisStatus__ros_msg_type *>(untyped_ros_message);
  (void)ros_message;

  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // Field name: last_command_id
  {
    size_t item_size = sizeof(ros_message->last_command_id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: last_command_result
  {
    size_t item_size = sizeof(ros_message->last_command_result);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: last_command_error
  {
    size_t item_size = sizeof(ros_message->last_command_error);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: action_id
  {
    size_t item_size = sizeof(ros_message->action_id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: action_state
  {
    size_t item_size = sizeof(ros_message->action_state);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: fault
  {
    size_t item_size = sizeof(ros_message->fault);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: emergency_stopped
  {
    size_t item_size = sizeof(ros_message->emergency_stopped);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: remaining_x_m
  {
    size_t item_size = sizeof(ros_message->remaining_x_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: remaining_y_m
  {
    size_t item_size = sizeof(ros_message->remaining_y_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: remaining_yaw_rad
  {
    size_t item_size = sizeof(ros_message->remaining_yaw_rad);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: x_m
  {
    size_t item_size = sizeof(ros_message->x_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: y_m
  {
    size_t item_size = sizeof(ros_message->y_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: yaw_rad
  {
    size_t item_size = sizeof(ros_message->yaw_rad);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: vx_mps
  {
    size_t item_size = sizeof(ros_message->vx_mps);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: vy_mps
  {
    size_t item_size = sizeof(ros_message->vy_mps);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: wz_rad_s
  {
    size_t item_size = sizeof(ros_message->wz_rad_s);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: wheel_target_mps
  {
    size_t array_size = 4;
    auto array_ptr = ros_message->wheel_target_mps;
    (void)array_ptr;
    size_t item_size = sizeof(array_ptr[0]);
    current_alignment += array_size * item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: wheel_measured_mps
  {
    size_t array_size = 4;
    auto array_ptr = ros_message->wheel_measured_mps;
    (void)array_ptr;
    size_t item_size = sizeof(array_ptr[0]);
    current_alignment += array_size * item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: wheel_duty
  {
    size_t array_size = 4;
    auto array_ptr = ros_message->wheel_duty;
    (void)array_ptr;
    size_t item_size = sizeof(array_ptr[0]);
    current_alignment += array_size * item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: wheel_encoder_count
  {
    size_t array_size = 4;
    auto array_ptr = ros_message->wheel_encoder_count;
    (void)array_ptr;
    size_t item_size = sizeof(array_ptr[0]);
    current_alignment += array_size * item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t max_serialized_size_key_chassis_interfaces__msg__ChassisStatus(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment)
{
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  size_t last_member_size = 0;
  (void)last_member_size;
  (void)padding;
  (void)wchar_size;

  full_bounded = true;
  is_plain = true;
  // Field name: last_command_id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: last_command_result
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: last_command_error
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: action_id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: action_state
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: fault
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: emergency_stopped
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: remaining_x_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: remaining_y_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: remaining_yaw_rad
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: x_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: y_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: yaw_rad
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: vx_mps
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: vy_mps
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: wz_rad_s
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: wheel_target_mps
  {
    size_t array_size = 4;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: wheel_measured_mps
  {
    size_t array_size = 4;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: wheel_duty
  {
    size_t array_size = 4;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: wheel_encoder_count
  {
    size_t array_size = 4;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  size_t ret_val = current_alignment - initial_alignment;
  if (is_plain) {
    // All members are plain, and type is not empty.
    // We still need to check that the in-memory alignment
    // is the same as the CDR mandated alignment.
    using DataType = chassis_interfaces__msg__ChassisStatus;
    is_plain =
      (
      offsetof(DataType, wheel_encoder_count) +
      last_member_size
      ) == ret_val;
  }
  return ret_val;
}


static bool _ChassisStatus__cdr_serialize(
  const void * untyped_ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  const chassis_interfaces__msg__ChassisStatus * ros_message = static_cast<const chassis_interfaces__msg__ChassisStatus *>(untyped_ros_message);
  (void)ros_message;
  return cdr_serialize_chassis_interfaces__msg__ChassisStatus(ros_message, cdr);
}

static bool _ChassisStatus__cdr_deserialize(
  eprosima::fastcdr::Cdr & cdr,
  void * untyped_ros_message)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  chassis_interfaces__msg__ChassisStatus * ros_message = static_cast<chassis_interfaces__msg__ChassisStatus *>(untyped_ros_message);
  (void)ros_message;
  return cdr_deserialize_chassis_interfaces__msg__ChassisStatus(cdr, ros_message);
}

static uint32_t _ChassisStatus__get_serialized_size(const void * untyped_ros_message)
{
  return static_cast<uint32_t>(
    get_serialized_size_chassis_interfaces__msg__ChassisStatus(
      untyped_ros_message, 0));
}

static size_t _ChassisStatus__max_serialized_size(char & bounds_info)
{
  bool full_bounded;
  bool is_plain;
  size_t ret_val;

  ret_val = max_serialized_size_chassis_interfaces__msg__ChassisStatus(
    full_bounded, is_plain, 0);

  bounds_info =
    is_plain ? ROSIDL_TYPESUPPORT_FASTRTPS_PLAIN_TYPE :
    full_bounded ? ROSIDL_TYPESUPPORT_FASTRTPS_BOUNDED_TYPE : ROSIDL_TYPESUPPORT_FASTRTPS_UNBOUNDED_TYPE;
  return ret_val;
}


static message_type_support_callbacks_t __callbacks_ChassisStatus = {
  "chassis_interfaces::msg",
  "ChassisStatus",
  _ChassisStatus__cdr_serialize,
  _ChassisStatus__cdr_deserialize,
  _ChassisStatus__get_serialized_size,
  _ChassisStatus__max_serialized_size,
  nullptr
};

static rosidl_message_type_support_t _ChassisStatus__type_support = {
  rosidl_typesupport_fastrtps_c__identifier,
  &__callbacks_ChassisStatus,
  get_message_typesupport_handle_function,
  &chassis_interfaces__msg__ChassisStatus__get_type_hash,
  &chassis_interfaces__msg__ChassisStatus__get_type_description,
  &chassis_interfaces__msg__ChassisStatus__get_type_description_sources,
};

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, chassis_interfaces, msg, ChassisStatus)() {
  return &_ChassisStatus__type_support;
}

#if defined(__cplusplus)
}
#endif

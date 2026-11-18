// generated from rosidl_typesupport_microxrcedds_c/resource/idl__type_support_c.c.em
// with input from chassis_interfaces:msg/ChassisStatus.idl
// generated code does not contain a copyright notice
#include "chassis_interfaces/msg/detail/chassis_status__rosidl_typesupport_microxrcedds_c.h"
#include "chassis_interfaces/msg/detail/chassis_status__functions.h"


#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "rosidl_typesupport_microxrcedds_c/identifier.h"
#include "rosidl_typesupport_microxrcedds_c/message_type_support.h"
#include "chassis_interfaces/msg/rosidl_typesupport_microxrcedds_c__visibility_control.h"
#include "chassis_interfaces/msg/detail/chassis_status__struct.h"
#include "chassis_interfaces/msg/detail/chassis_status__functions.h"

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

#define MICROXRCEDDS_PADDING sizeof(uint32_t)

// includes and forward declarations of message dependencies and their conversion functions

#if defined(__cplusplus)
extern "C"
{
#endif


// forward declare type support functions


typedef chassis_interfaces__msg__ChassisStatus _ChassisStatus__ros_msg_type;

static bool _ChassisStatus__cdr_serialize(
  const void * untyped_ros_message,
  ucdrBuffer * cdr)
{
  (void) untyped_ros_message;
  (void) cdr;

  bool rv = false;

  if (!untyped_ros_message) {
    return false;
  }

  _ChassisStatus__ros_msg_type * ros_message = (_ChassisStatus__ros_msg_type *)(untyped_ros_message);
  (void)ros_message;

  // Member: last_command_id
  rv = ucdr_serialize_uint32_t(cdr, ros_message->last_command_id);
  // Member: last_command_result
  rv = ucdr_serialize_uint8_t(cdr, ros_message->last_command_result);
  // Member: last_command_error
  rv = ucdr_serialize_int32_t(cdr, ros_message->last_command_error);
  // Member: action_id
  rv = ucdr_serialize_uint32_t(cdr, ros_message->action_id);
  // Member: action_state
  rv = ucdr_serialize_uint8_t(cdr, ros_message->action_state);
  // Member: fault
  rv = ucdr_serialize_uint8_t(cdr, ros_message->fault);
  // Member: emergency_stopped
  rv = ucdr_serialize_bool(cdr, (ros_message->emergency_stopped) ? 0x01 : 0x00);
  // Member: remaining_x_m
  rv = ucdr_serialize_float(cdr, ros_message->remaining_x_m);
  // Member: remaining_y_m
  rv = ucdr_serialize_float(cdr, ros_message->remaining_y_m);
  // Member: remaining_yaw_rad
  rv = ucdr_serialize_float(cdr, ros_message->remaining_yaw_rad);
  // Member: x_m
  rv = ucdr_serialize_double(cdr, ros_message->x_m);
  // Member: y_m
  rv = ucdr_serialize_double(cdr, ros_message->y_m);
  // Member: yaw_rad
  rv = ucdr_serialize_double(cdr, ros_message->yaw_rad);
  // Member: vx_mps
  rv = ucdr_serialize_float(cdr, ros_message->vx_mps);
  // Member: vy_mps
  rv = ucdr_serialize_float(cdr, ros_message->vy_mps);
  // Member: wz_rad_s
  rv = ucdr_serialize_float(cdr, ros_message->wz_rad_s);
  // Member: wheel_target_mps
  {
    const size_t size = 4;
    rv = ucdr_serialize_array_float(cdr, ros_message->wheel_target_mps, size);
  }
  // Member: wheel_measured_mps
  {
    const size_t size = 4;
    rv = ucdr_serialize_array_float(cdr, ros_message->wheel_measured_mps, size);
  }
  // Member: wheel_duty
  {
    const size_t size = 4;
    rv = ucdr_serialize_array_float(cdr, ros_message->wheel_duty, size);
  }
  // Member: wheel_encoder_count
  {
    const size_t size = 4;
    rv = ucdr_serialize_array_int32_t(cdr, ros_message->wheel_encoder_count, size);
  }

  return rv;
}

static bool _ChassisStatus__cdr_deserialize(
  ucdrBuffer * cdr,
  void * untyped_ros_message)
{
  (void) cdr;

  bool rv = false;

  if (!untyped_ros_message) {
    return false;
  }
  _ChassisStatus__ros_msg_type * ros_message = (_ChassisStatus__ros_msg_type *)(untyped_ros_message);
  (void)ros_message;

  // Field name: last_command_id
  rv = ucdr_deserialize_uint32_t(cdr, &ros_message->last_command_id);
  // Field name: last_command_result
  rv = ucdr_deserialize_uint8_t(cdr, &ros_message->last_command_result);
  // Field name: last_command_error
  rv = ucdr_deserialize_int32_t(cdr, &ros_message->last_command_error);
  // Field name: action_id
  rv = ucdr_deserialize_uint32_t(cdr, &ros_message->action_id);
  // Field name: action_state
  rv = ucdr_deserialize_uint8_t(cdr, &ros_message->action_state);
  // Field name: fault
  rv = ucdr_deserialize_uint8_t(cdr, &ros_message->fault);
  // Field name: emergency_stopped
  rv = ucdr_deserialize_bool(cdr, &ros_message->emergency_stopped);
  // Field name: remaining_x_m
  rv = ucdr_deserialize_float(cdr, &ros_message->remaining_x_m);
  // Field name: remaining_y_m
  rv = ucdr_deserialize_float(cdr, &ros_message->remaining_y_m);
  // Field name: remaining_yaw_rad
  rv = ucdr_deserialize_float(cdr, &ros_message->remaining_yaw_rad);
  // Field name: x_m
  rv = ucdr_deserialize_double(cdr, &ros_message->x_m);
  // Field name: y_m
  rv = ucdr_deserialize_double(cdr, &ros_message->y_m);
  // Field name: yaw_rad
  rv = ucdr_deserialize_double(cdr, &ros_message->yaw_rad);
  // Field name: vx_mps
  rv = ucdr_deserialize_float(cdr, &ros_message->vx_mps);
  // Field name: vy_mps
  rv = ucdr_deserialize_float(cdr, &ros_message->vy_mps);
  // Field name: wz_rad_s
  rv = ucdr_deserialize_float(cdr, &ros_message->wz_rad_s);
  // Field name: wheel_target_mps
  {
    const size_t size = 4;
    rv = ucdr_deserialize_array_float(cdr, ros_message->wheel_target_mps, size);
  }
  // Field name: wheel_measured_mps
  {
    const size_t size = 4;
    rv = ucdr_deserialize_array_float(cdr, ros_message->wheel_measured_mps, size);
  }
  // Field name: wheel_duty
  {
    const size_t size = 4;
    rv = ucdr_deserialize_array_float(cdr, ros_message->wheel_duty, size);
  }
  // Field name: wheel_encoder_count
  {
    const size_t size = 4;
    rv = ucdr_deserialize_array_int32_t(cdr, ros_message->wheel_encoder_count, size);
  }
  return rv;
}

ROSIDL_TYPESUPPORT_MICROXRCEDDS_C_PUBLIC_chassis_interfaces
size_t get_serialized_size_chassis_interfaces__msg__ChassisStatus(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  if (!untyped_ros_message) {
    return 0;
  }

  const _ChassisStatus__ros_msg_type * ros_message = (const _ChassisStatus__ros_msg_type *)(untyped_ros_message);
  (void)ros_message;

  const size_t initial_alignment = current_alignment;

  // Member: last_command_id
  {
    const size_t item_size = sizeof(ros_message->last_command_id);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: last_command_result
  {
    const size_t item_size = sizeof(ros_message->last_command_result);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: last_command_error
  {
    const size_t item_size = sizeof(ros_message->last_command_error);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: action_id
  {
    const size_t item_size = sizeof(ros_message->action_id);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: action_state
  {
    const size_t item_size = sizeof(ros_message->action_state);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: fault
  {
    const size_t item_size = sizeof(ros_message->fault);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: emergency_stopped
  {
    const size_t item_size = sizeof(ros_message->emergency_stopped);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: remaining_x_m
  {
    const size_t item_size = sizeof(ros_message->remaining_x_m);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: remaining_y_m
  {
    const size_t item_size = sizeof(ros_message->remaining_y_m);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: remaining_yaw_rad
  {
    const size_t item_size = sizeof(ros_message->remaining_yaw_rad);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: x_m
  {
    const size_t item_size = sizeof(ros_message->x_m);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: y_m
  {
    const size_t item_size = sizeof(ros_message->y_m);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: yaw_rad
  {
    const size_t item_size = sizeof(ros_message->yaw_rad);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: vx_mps
  {
    const size_t item_size = sizeof(ros_message->vx_mps);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: vy_mps
  {
    const size_t item_size = sizeof(ros_message->vy_mps);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: wz_rad_s
  {
    const size_t item_size = sizeof(ros_message->wz_rad_s);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: wheel_target_mps
  {
    const size_t array_size = 4;
    const size_t item_size = sizeof(ros_message->wheel_target_mps[0]);
    current_alignment += ucdr_alignment(current_alignment, item_size) + (array_size * item_size);
  }
  // Member: wheel_measured_mps
  {
    const size_t array_size = 4;
    const size_t item_size = sizeof(ros_message->wheel_measured_mps[0]);
    current_alignment += ucdr_alignment(current_alignment, item_size) + (array_size * item_size);
  }
  // Member: wheel_duty
  {
    const size_t array_size = 4;
    const size_t item_size = sizeof(ros_message->wheel_duty[0]);
    current_alignment += ucdr_alignment(current_alignment, item_size) + (array_size * item_size);
  }
  // Member: wheel_encoder_count
  {
    const size_t array_size = 4;
    const size_t item_size = sizeof(ros_message->wheel_encoder_count[0]);
    current_alignment += ucdr_alignment(current_alignment, item_size) + (array_size * item_size);
  }

  return current_alignment - initial_alignment;
}

static uint32_t _ChassisStatus__get_serialized_size(const void * untyped_ros_message)
{
  return (uint32_t)(
    get_serialized_size_chassis_interfaces__msg__ChassisStatus(
      untyped_ros_message, 0));
}

ROSIDL_TYPESUPPORT_MICROXRCEDDS_C_PUBLIC_chassis_interfaces
size_t max_serialized_size_chassis_interfaces__msg__ChassisStatus(
  bool * full_bounded,
  size_t current_alignment)
{
  (void) current_alignment;
  *full_bounded = true;

  const size_t initial_alignment = current_alignment;

  // Member: last_command_id
  current_alignment += ucdr_alignment(current_alignment, sizeof(uint32_t)) + sizeof(uint32_t);
  // Member: last_command_result
  current_alignment += ucdr_alignment(current_alignment, sizeof(uint8_t)) + sizeof(uint8_t);
  // Member: last_command_error
  current_alignment += ucdr_alignment(current_alignment, sizeof(int32_t)) + sizeof(int32_t);
  // Member: action_id
  current_alignment += ucdr_alignment(current_alignment, sizeof(uint32_t)) + sizeof(uint32_t);
  // Member: action_state
  current_alignment += ucdr_alignment(current_alignment, sizeof(uint8_t)) + sizeof(uint8_t);
  // Member: fault
  current_alignment += ucdr_alignment(current_alignment, sizeof(uint8_t)) + sizeof(uint8_t);
  // Member: emergency_stopped
  current_alignment += ucdr_alignment(current_alignment, sizeof(bool)) + sizeof(bool);
  // Member: remaining_x_m
  current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + sizeof(float);
  // Member: remaining_y_m
  current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + sizeof(float);
  // Member: remaining_yaw_rad
  current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + sizeof(float);
  // Member: x_m
  current_alignment += ucdr_alignment(current_alignment, sizeof(double)) + sizeof(double);
  // Member: y_m
  current_alignment += ucdr_alignment(current_alignment, sizeof(double)) + sizeof(double);
  // Member: yaw_rad
  current_alignment += ucdr_alignment(current_alignment, sizeof(double)) + sizeof(double);
  // Member: vx_mps
  current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + sizeof(float);
  // Member: vy_mps
  current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + sizeof(float);
  // Member: wz_rad_s
  current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + sizeof(float);
  // Member: wheel_target_mps
  {
    const size_t array_size = 4;
    current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + (array_size * sizeof(float));
  }
  // Member: wheel_measured_mps
  {
    const size_t array_size = 4;
    current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + (array_size * sizeof(float));
  }
  // Member: wheel_duty
  {
    const size_t array_size = 4;
    current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + (array_size * sizeof(float));
  }
  // Member: wheel_encoder_count
  {
    const size_t array_size = 4;
    current_alignment += ucdr_alignment(current_alignment, sizeof(int32_t)) + (array_size * sizeof(int32_t));
  }

  return current_alignment - initial_alignment;
}

static size_t _ChassisStatus__max_serialized_size()
{
  bool full_bounded;
  return max_serialized_size_chassis_interfaces__msg__ChassisStatus(&full_bounded, 0);
}

static message_type_support_callbacks_t __callbacks_ChassisStatus = {
  "chassis_interfaces::msg",
  "ChassisStatus",
  _ChassisStatus__cdr_serialize,
  _ChassisStatus__cdr_deserialize,
  _ChassisStatus__get_serialized_size,
  get_serialized_size_chassis_interfaces__msg__ChassisStatus,
  _ChassisStatus__max_serialized_size
};

static rosidl_message_type_support_t _ChassisStatus__type_support = {
  ROSIDL_TYPESUPPORT_MICROXRCEDDS_C__IDENTIFIER_VALUE,
  &__callbacks_ChassisStatus,
  get_message_typesupport_handle_function,

  &chassis_interfaces__msg__ChassisStatus__get_type_hash,
  &chassis_interfaces__msg__ChassisStatus__get_type_description,
  &chassis_interfaces__msg__ChassisStatus__get_type_description_sources,
};

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_microxrcedds_c, chassis_interfaces, msg, ChassisStatus)() {
  return &_ChassisStatus__type_support;
}

#if defined(__cplusplus)
}
#endif

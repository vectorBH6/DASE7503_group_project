// generated from rosidl_typesupport_microxrcedds_c/resource/idl__type_support_c.c.em
// with input from chassis_interfaces:msg/RelativeMove.idl
// generated code does not contain a copyright notice
#include "chassis_interfaces/msg/detail/relative_move__rosidl_typesupport_microxrcedds_c.h"
#include "chassis_interfaces/msg/detail/relative_move__functions.h"


#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "rosidl_typesupport_microxrcedds_c/identifier.h"
#include "rosidl_typesupport_microxrcedds_c/message_type_support.h"
#include "chassis_interfaces/msg/rosidl_typesupport_microxrcedds_c__visibility_control.h"
#include "chassis_interfaces/msg/detail/relative_move__struct.h"
#include "chassis_interfaces/msg/detail/relative_move__functions.h"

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


typedef chassis_interfaces__msg__RelativeMove _RelativeMove__ros_msg_type;

static bool _RelativeMove__cdr_serialize(
  const void * untyped_ros_message,
  ucdrBuffer * cdr)
{
  (void) untyped_ros_message;
  (void) cdr;

  bool rv = false;

  if (!untyped_ros_message) {
    return false;
  }

  _RelativeMove__ros_msg_type * ros_message = (_RelativeMove__ros_msg_type *)(untyped_ros_message);
  (void)ros_message;

  // Member: request_id
  rv = ucdr_serialize_uint32_t(cdr, ros_message->request_id);
  // Member: dx_m
  rv = ucdr_serialize_float(cdr, ros_message->dx_m);
  // Member: dy_m
  rv = ucdr_serialize_float(cdr, ros_message->dy_m);
  // Member: dyaw_rad
  rv = ucdr_serialize_float(cdr, ros_message->dyaw_rad);
  // Member: max_linear_speed_mps
  rv = ucdr_serialize_float(cdr, ros_message->max_linear_speed_mps);
  // Member: max_angular_speed_rad_s
  rv = ucdr_serialize_float(cdr, ros_message->max_angular_speed_rad_s);
  // Member: timeout_ms
  rv = ucdr_serialize_uint32_t(cdr, ros_message->timeout_ms);

  return rv;
}

static bool _RelativeMove__cdr_deserialize(
  ucdrBuffer * cdr,
  void * untyped_ros_message)
{
  (void) cdr;

  bool rv = false;

  if (!untyped_ros_message) {
    return false;
  }
  _RelativeMove__ros_msg_type * ros_message = (_RelativeMove__ros_msg_type *)(untyped_ros_message);
  (void)ros_message;

  // Field name: request_id
  rv = ucdr_deserialize_uint32_t(cdr, &ros_message->request_id);
  // Field name: dx_m
  rv = ucdr_deserialize_float(cdr, &ros_message->dx_m);
  // Field name: dy_m
  rv = ucdr_deserialize_float(cdr, &ros_message->dy_m);
  // Field name: dyaw_rad
  rv = ucdr_deserialize_float(cdr, &ros_message->dyaw_rad);
  // Field name: max_linear_speed_mps
  rv = ucdr_deserialize_float(cdr, &ros_message->max_linear_speed_mps);
  // Field name: max_angular_speed_rad_s
  rv = ucdr_deserialize_float(cdr, &ros_message->max_angular_speed_rad_s);
  // Field name: timeout_ms
  rv = ucdr_deserialize_uint32_t(cdr, &ros_message->timeout_ms);
  return rv;
}

ROSIDL_TYPESUPPORT_MICROXRCEDDS_C_PUBLIC_chassis_interfaces
size_t get_serialized_size_chassis_interfaces__msg__RelativeMove(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  if (!untyped_ros_message) {
    return 0;
  }

  const _RelativeMove__ros_msg_type * ros_message = (const _RelativeMove__ros_msg_type *)(untyped_ros_message);
  (void)ros_message;

  const size_t initial_alignment = current_alignment;

  // Member: request_id
  {
    const size_t item_size = sizeof(ros_message->request_id);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: dx_m
  {
    const size_t item_size = sizeof(ros_message->dx_m);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: dy_m
  {
    const size_t item_size = sizeof(ros_message->dy_m);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: dyaw_rad
  {
    const size_t item_size = sizeof(ros_message->dyaw_rad);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: max_linear_speed_mps
  {
    const size_t item_size = sizeof(ros_message->max_linear_speed_mps);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: max_angular_speed_rad_s
  {
    const size_t item_size = sizeof(ros_message->max_angular_speed_rad_s);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: timeout_ms
  {
    const size_t item_size = sizeof(ros_message->timeout_ms);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }

  return current_alignment - initial_alignment;
}

static uint32_t _RelativeMove__get_serialized_size(const void * untyped_ros_message)
{
  return (uint32_t)(
    get_serialized_size_chassis_interfaces__msg__RelativeMove(
      untyped_ros_message, 0));
}

ROSIDL_TYPESUPPORT_MICROXRCEDDS_C_PUBLIC_chassis_interfaces
size_t max_serialized_size_chassis_interfaces__msg__RelativeMove(
  bool * full_bounded,
  size_t current_alignment)
{
  (void) current_alignment;
  *full_bounded = true;

  const size_t initial_alignment = current_alignment;

  // Member: request_id
  current_alignment += ucdr_alignment(current_alignment, sizeof(uint32_t)) + sizeof(uint32_t);
  // Member: dx_m
  current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + sizeof(float);
  // Member: dy_m
  current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + sizeof(float);
  // Member: dyaw_rad
  current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + sizeof(float);
  // Member: max_linear_speed_mps
  current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + sizeof(float);
  // Member: max_angular_speed_rad_s
  current_alignment += ucdr_alignment(current_alignment, sizeof(float)) + sizeof(float);
  // Member: timeout_ms
  current_alignment += ucdr_alignment(current_alignment, sizeof(uint32_t)) + sizeof(uint32_t);

  return current_alignment - initial_alignment;
}

static size_t _RelativeMove__max_serialized_size()
{
  bool full_bounded;
  return max_serialized_size_chassis_interfaces__msg__RelativeMove(&full_bounded, 0);
}

static message_type_support_callbacks_t __callbacks_RelativeMove = {
  "chassis_interfaces::msg",
  "RelativeMove",
  _RelativeMove__cdr_serialize,
  _RelativeMove__cdr_deserialize,
  _RelativeMove__get_serialized_size,
  get_serialized_size_chassis_interfaces__msg__RelativeMove,
  _RelativeMove__max_serialized_size
};

static rosidl_message_type_support_t _RelativeMove__type_support = {
  ROSIDL_TYPESUPPORT_MICROXRCEDDS_C__IDENTIFIER_VALUE,
  &__callbacks_RelativeMove,
  get_message_typesupport_handle_function,

  &chassis_interfaces__msg__RelativeMove__get_type_hash,
  &chassis_interfaces__msg__RelativeMove__get_type_description,
  &chassis_interfaces__msg__RelativeMove__get_type_description_sources,
};

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_microxrcedds_c, chassis_interfaces, msg, RelativeMove)() {
  return &_RelativeMove__type_support;
}

#if defined(__cplusplus)
}
#endif

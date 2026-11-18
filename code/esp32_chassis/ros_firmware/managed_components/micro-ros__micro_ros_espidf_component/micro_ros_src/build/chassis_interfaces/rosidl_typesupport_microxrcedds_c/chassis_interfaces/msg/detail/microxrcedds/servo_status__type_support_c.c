// generated from rosidl_typesupport_microxrcedds_c/resource/idl__type_support_c.c.em
// with input from chassis_interfaces:msg/ServoStatus.idl
// generated code does not contain a copyright notice
#include "chassis_interfaces/msg/detail/servo_status__rosidl_typesupport_microxrcedds_c.h"
#include "chassis_interfaces/msg/detail/servo_status__functions.h"


#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "rosidl_typesupport_microxrcedds_c/identifier.h"
#include "rosidl_typesupport_microxrcedds_c/message_type_support.h"
#include "chassis_interfaces/msg/rosidl_typesupport_microxrcedds_c__visibility_control.h"
#include "chassis_interfaces/msg/detail/servo_status__struct.h"
#include "chassis_interfaces/msg/detail/servo_status__functions.h"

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


typedef chassis_interfaces__msg__ServoStatus _ServoStatus__ros_msg_type;

static bool _ServoStatus__cdr_serialize(
  const void * untyped_ros_message,
  ucdrBuffer * cdr)
{
  (void) untyped_ros_message;
  (void) cdr;

  bool rv = false;

  if (!untyped_ros_message) {
    return false;
  }

  _ServoStatus__ros_msg_type * ros_message = (_ServoStatus__ros_msg_type *)(untyped_ros_message);
  (void)ros_message;

  // Member: request_id
  rv = ucdr_serialize_uint32_t(cdr, ros_message->request_id);
  // Member: servo_id
  rv = ucdr_serialize_uint8_t(cdr, ros_message->servo_id);
  // Member: angle_deg
  rv = ucdr_serialize_uint16_t(cdr, ros_message->angle_deg);
  // Member: pulse_us
  rv = ucdr_serialize_uint32_t(cdr, ros_message->pulse_us);
  // Member: accepted
  rv = ucdr_serialize_bool(cdr, (ros_message->accepted) ? 0x01 : 0x00);
  // Member: error_code
  rv = ucdr_serialize_int32_t(cdr, ros_message->error_code);

  return rv;
}

static bool _ServoStatus__cdr_deserialize(
  ucdrBuffer * cdr,
  void * untyped_ros_message)
{
  (void) cdr;

  bool rv = false;

  if (!untyped_ros_message) {
    return false;
  }
  _ServoStatus__ros_msg_type * ros_message = (_ServoStatus__ros_msg_type *)(untyped_ros_message);
  (void)ros_message;

  // Field name: request_id
  rv = ucdr_deserialize_uint32_t(cdr, &ros_message->request_id);
  // Field name: servo_id
  rv = ucdr_deserialize_uint8_t(cdr, &ros_message->servo_id);
  // Field name: angle_deg
  rv = ucdr_deserialize_uint16_t(cdr, &ros_message->angle_deg);
  // Field name: pulse_us
  rv = ucdr_deserialize_uint32_t(cdr, &ros_message->pulse_us);
  // Field name: accepted
  rv = ucdr_deserialize_bool(cdr, &ros_message->accepted);
  // Field name: error_code
  rv = ucdr_deserialize_int32_t(cdr, &ros_message->error_code);
  return rv;
}

ROSIDL_TYPESUPPORT_MICROXRCEDDS_C_PUBLIC_chassis_interfaces
size_t get_serialized_size_chassis_interfaces__msg__ServoStatus(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  if (!untyped_ros_message) {
    return 0;
  }

  const _ServoStatus__ros_msg_type * ros_message = (const _ServoStatus__ros_msg_type *)(untyped_ros_message);
  (void)ros_message;

  const size_t initial_alignment = current_alignment;

  // Member: request_id
  {
    const size_t item_size = sizeof(ros_message->request_id);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: servo_id
  {
    const size_t item_size = sizeof(ros_message->servo_id);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: angle_deg
  {
    const size_t item_size = sizeof(ros_message->angle_deg);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: pulse_us
  {
    const size_t item_size = sizeof(ros_message->pulse_us);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: accepted
  {
    const size_t item_size = sizeof(ros_message->accepted);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }
  // Member: error_code
  {
    const size_t item_size = sizeof(ros_message->error_code);
    current_alignment += ucdr_alignment(current_alignment, item_size) + item_size;
  }

  return current_alignment - initial_alignment;
}

static uint32_t _ServoStatus__get_serialized_size(const void * untyped_ros_message)
{
  return (uint32_t)(
    get_serialized_size_chassis_interfaces__msg__ServoStatus(
      untyped_ros_message, 0));
}

ROSIDL_TYPESUPPORT_MICROXRCEDDS_C_PUBLIC_chassis_interfaces
size_t max_serialized_size_chassis_interfaces__msg__ServoStatus(
  bool * full_bounded,
  size_t current_alignment)
{
  (void) current_alignment;
  *full_bounded = true;

  const size_t initial_alignment = current_alignment;

  // Member: request_id
  current_alignment += ucdr_alignment(current_alignment, sizeof(uint32_t)) + sizeof(uint32_t);
  // Member: servo_id
  current_alignment += ucdr_alignment(current_alignment, sizeof(uint8_t)) + sizeof(uint8_t);
  // Member: angle_deg
  current_alignment += ucdr_alignment(current_alignment, sizeof(uint16_t)) + sizeof(uint16_t);
  // Member: pulse_us
  current_alignment += ucdr_alignment(current_alignment, sizeof(uint32_t)) + sizeof(uint32_t);
  // Member: accepted
  current_alignment += ucdr_alignment(current_alignment, sizeof(bool)) + sizeof(bool);
  // Member: error_code
  current_alignment += ucdr_alignment(current_alignment, sizeof(int32_t)) + sizeof(int32_t);

  return current_alignment - initial_alignment;
}

static size_t _ServoStatus__max_serialized_size()
{
  bool full_bounded;
  return max_serialized_size_chassis_interfaces__msg__ServoStatus(&full_bounded, 0);
}

static message_type_support_callbacks_t __callbacks_ServoStatus = {
  "chassis_interfaces::msg",
  "ServoStatus",
  _ServoStatus__cdr_serialize,
  _ServoStatus__cdr_deserialize,
  _ServoStatus__get_serialized_size,
  get_serialized_size_chassis_interfaces__msg__ServoStatus,
  _ServoStatus__max_serialized_size
};

static rosidl_message_type_support_t _ServoStatus__type_support = {
  ROSIDL_TYPESUPPORT_MICROXRCEDDS_C__IDENTIFIER_VALUE,
  &__callbacks_ServoStatus,
  get_message_typesupport_handle_function,

  &chassis_interfaces__msg__ServoStatus__get_type_hash,
  &chassis_interfaces__msg__ServoStatus__get_type_description,
  &chassis_interfaces__msg__ServoStatus__get_type_description_sources,
};

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_microxrcedds_c, chassis_interfaces, msg, ServoStatus)() {
  return &_ServoStatus__type_support;
}

#if defined(__cplusplus)
}
#endif

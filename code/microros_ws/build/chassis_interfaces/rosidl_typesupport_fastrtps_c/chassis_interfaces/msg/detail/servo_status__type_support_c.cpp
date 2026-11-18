// generated from rosidl_typesupport_fastrtps_c/resource/idl__type_support_c.cpp.em
// with input from chassis_interfaces:msg/ServoStatus.idl
// generated code does not contain a copyright notice
#include "chassis_interfaces/msg/detail/servo_status__rosidl_typesupport_fastrtps_c.h"


#include <cassert>
#include <cstddef>
#include <limits>
#include <string>
#include "rosidl_typesupport_fastrtps_c/identifier.h"
#include "rosidl_typesupport_fastrtps_c/serialization_helpers.hpp"
#include "rosidl_typesupport_fastrtps_c/wstring_conversion.hpp"
#include "rosidl_typesupport_fastrtps_cpp/message_type_support.h"
#include "chassis_interfaces/msg/rosidl_typesupport_fastrtps_c__visibility_control.h"
#include "chassis_interfaces/msg/detail/servo_status__struct.h"
#include "chassis_interfaces/msg/detail/servo_status__functions.h"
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


using _ServoStatus__ros_msg_type = chassis_interfaces__msg__ServoStatus;


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_serialize_chassis_interfaces__msg__ServoStatus(
  const chassis_interfaces__msg__ServoStatus * ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Field name: request_id
  {
    cdr << ros_message->request_id;
  }

  // Field name: servo_id
  {
    cdr << ros_message->servo_id;
  }

  // Field name: angle_deg
  {
    cdr << ros_message->angle_deg;
  }

  // Field name: pulse_us
  {
    cdr << ros_message->pulse_us;
  }

  // Field name: accepted
  {
    cdr << (ros_message->accepted ? true : false);
  }

  // Field name: error_code
  {
    cdr << ros_message->error_code;
  }

  return true;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_deserialize_chassis_interfaces__msg__ServoStatus(
  eprosima::fastcdr::Cdr & cdr,
  chassis_interfaces__msg__ServoStatus * ros_message)
{
  // Field name: request_id
  {
    cdr >> ros_message->request_id;
  }

  // Field name: servo_id
  {
    cdr >> ros_message->servo_id;
  }

  // Field name: angle_deg
  {
    cdr >> ros_message->angle_deg;
  }

  // Field name: pulse_us
  {
    cdr >> ros_message->pulse_us;
  }

  // Field name: accepted
  {
    uint8_t tmp;
    cdr >> tmp;
    ros_message->accepted = tmp ? true : false;
  }

  // Field name: error_code
  {
    cdr >> ros_message->error_code;
  }

  return true;
}  // NOLINT(readability/fn_size)


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t get_serialized_size_chassis_interfaces__msg__ServoStatus(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _ServoStatus__ros_msg_type * ros_message = static_cast<const _ServoStatus__ros_msg_type *>(untyped_ros_message);
  (void)ros_message;
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // Field name: request_id
  {
    size_t item_size = sizeof(ros_message->request_id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: servo_id
  {
    size_t item_size = sizeof(ros_message->servo_id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: angle_deg
  {
    size_t item_size = sizeof(ros_message->angle_deg);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: pulse_us
  {
    size_t item_size = sizeof(ros_message->pulse_us);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: accepted
  {
    size_t item_size = sizeof(ros_message->accepted);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: error_code
  {
    size_t item_size = sizeof(ros_message->error_code);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t max_serialized_size_chassis_interfaces__msg__ServoStatus(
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

  // Field name: request_id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: servo_id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: angle_deg
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint16_t);
    current_alignment += array_size * sizeof(uint16_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint16_t));
  }

  // Field name: pulse_us
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: accepted
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: error_code
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }


  size_t ret_val = current_alignment - initial_alignment;
  if (is_plain) {
    // All members are plain, and type is not empty.
    // We still need to check that the in-memory alignment
    // is the same as the CDR mandated alignment.
    using DataType = chassis_interfaces__msg__ServoStatus;
    is_plain =
      (
      offsetof(DataType, error_code) +
      last_member_size
      ) == ret_val;
  }
  return ret_val;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_serialize_key_chassis_interfaces__msg__ServoStatus(
  const chassis_interfaces__msg__ServoStatus * ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Field name: request_id
  {
    cdr << ros_message->request_id;
  }

  // Field name: servo_id
  {
    cdr << ros_message->servo_id;
  }

  // Field name: angle_deg
  {
    cdr << ros_message->angle_deg;
  }

  // Field name: pulse_us
  {
    cdr << ros_message->pulse_us;
  }

  // Field name: accepted
  {
    cdr << (ros_message->accepted ? true : false);
  }

  // Field name: error_code
  {
    cdr << ros_message->error_code;
  }

  return true;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t get_serialized_size_key_chassis_interfaces__msg__ServoStatus(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _ServoStatus__ros_msg_type * ros_message = static_cast<const _ServoStatus__ros_msg_type *>(untyped_ros_message);
  (void)ros_message;

  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // Field name: request_id
  {
    size_t item_size = sizeof(ros_message->request_id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: servo_id
  {
    size_t item_size = sizeof(ros_message->servo_id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: angle_deg
  {
    size_t item_size = sizeof(ros_message->angle_deg);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: pulse_us
  {
    size_t item_size = sizeof(ros_message->pulse_us);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: accepted
  {
    size_t item_size = sizeof(ros_message->accepted);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: error_code
  {
    size_t item_size = sizeof(ros_message->error_code);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t max_serialized_size_key_chassis_interfaces__msg__ServoStatus(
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
  // Field name: request_id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: servo_id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: angle_deg
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint16_t);
    current_alignment += array_size * sizeof(uint16_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint16_t));
  }

  // Field name: pulse_us
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: accepted
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: error_code
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  size_t ret_val = current_alignment - initial_alignment;
  if (is_plain) {
    // All members are plain, and type is not empty.
    // We still need to check that the in-memory alignment
    // is the same as the CDR mandated alignment.
    using DataType = chassis_interfaces__msg__ServoStatus;
    is_plain =
      (
      offsetof(DataType, error_code) +
      last_member_size
      ) == ret_val;
  }
  return ret_val;
}


static bool _ServoStatus__cdr_serialize(
  const void * untyped_ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  const chassis_interfaces__msg__ServoStatus * ros_message = static_cast<const chassis_interfaces__msg__ServoStatus *>(untyped_ros_message);
  (void)ros_message;
  return cdr_serialize_chassis_interfaces__msg__ServoStatus(ros_message, cdr);
}

static bool _ServoStatus__cdr_deserialize(
  eprosima::fastcdr::Cdr & cdr,
  void * untyped_ros_message)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  chassis_interfaces__msg__ServoStatus * ros_message = static_cast<chassis_interfaces__msg__ServoStatus *>(untyped_ros_message);
  (void)ros_message;
  return cdr_deserialize_chassis_interfaces__msg__ServoStatus(cdr, ros_message);
}

static uint32_t _ServoStatus__get_serialized_size(const void * untyped_ros_message)
{
  return static_cast<uint32_t>(
    get_serialized_size_chassis_interfaces__msg__ServoStatus(
      untyped_ros_message, 0));
}

static size_t _ServoStatus__max_serialized_size(char & bounds_info)
{
  bool full_bounded;
  bool is_plain;
  size_t ret_val;

  ret_val = max_serialized_size_chassis_interfaces__msg__ServoStatus(
    full_bounded, is_plain, 0);

  bounds_info =
    is_plain ? ROSIDL_TYPESUPPORT_FASTRTPS_PLAIN_TYPE :
    full_bounded ? ROSIDL_TYPESUPPORT_FASTRTPS_BOUNDED_TYPE : ROSIDL_TYPESUPPORT_FASTRTPS_UNBOUNDED_TYPE;
  return ret_val;
}


static message_type_support_callbacks_t __callbacks_ServoStatus = {
  "chassis_interfaces::msg",
  "ServoStatus",
  _ServoStatus__cdr_serialize,
  _ServoStatus__cdr_deserialize,
  _ServoStatus__get_serialized_size,
  _ServoStatus__max_serialized_size,
  nullptr
};

static rosidl_message_type_support_t _ServoStatus__type_support = {
  rosidl_typesupport_fastrtps_c__identifier,
  &__callbacks_ServoStatus,
  get_message_typesupport_handle_function,
  &chassis_interfaces__msg__ServoStatus__get_type_hash,
  &chassis_interfaces__msg__ServoStatus__get_type_description,
  &chassis_interfaces__msg__ServoStatus__get_type_description_sources,
};

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, chassis_interfaces, msg, ServoStatus)() {
  return &_ServoStatus__type_support;
}

#if defined(__cplusplus)
}
#endif

// generated from rosidl_typesupport_fastrtps_c/resource/idl__type_support_c.cpp.em
// with input from chassis_interfaces:msg/RelativeMove.idl
// generated code does not contain a copyright notice
#include "chassis_interfaces/msg/detail/relative_move__rosidl_typesupport_fastrtps_c.h"


#include <cassert>
#include <cstddef>
#include <limits>
#include <string>
#include "rosidl_typesupport_fastrtps_c/identifier.h"
#include "rosidl_typesupport_fastrtps_c/serialization_helpers.hpp"
#include "rosidl_typesupport_fastrtps_c/wstring_conversion.hpp"
#include "rosidl_typesupport_fastrtps_cpp/message_type_support.h"
#include "chassis_interfaces/msg/rosidl_typesupport_fastrtps_c__visibility_control.h"
#include "chassis_interfaces/msg/detail/relative_move__struct.h"
#include "chassis_interfaces/msg/detail/relative_move__functions.h"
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


using _RelativeMove__ros_msg_type = chassis_interfaces__msg__RelativeMove;


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_serialize_chassis_interfaces__msg__RelativeMove(
  const chassis_interfaces__msg__RelativeMove * ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Field name: request_id
  {
    cdr << ros_message->request_id;
  }

  // Field name: dx_m
  {
    cdr << ros_message->dx_m;
  }

  // Field name: dy_m
  {
    cdr << ros_message->dy_m;
  }

  // Field name: dyaw_rad
  {
    cdr << ros_message->dyaw_rad;
  }

  // Field name: max_linear_speed_mps
  {
    cdr << ros_message->max_linear_speed_mps;
  }

  // Field name: max_angular_speed_rad_s
  {
    cdr << ros_message->max_angular_speed_rad_s;
  }

  // Field name: timeout_ms
  {
    cdr << ros_message->timeout_ms;
  }

  return true;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_deserialize_chassis_interfaces__msg__RelativeMove(
  eprosima::fastcdr::Cdr & cdr,
  chassis_interfaces__msg__RelativeMove * ros_message)
{
  // Field name: request_id
  {
    cdr >> ros_message->request_id;
  }

  // Field name: dx_m
  {
    cdr >> ros_message->dx_m;
  }

  // Field name: dy_m
  {
    cdr >> ros_message->dy_m;
  }

  // Field name: dyaw_rad
  {
    cdr >> ros_message->dyaw_rad;
  }

  // Field name: max_linear_speed_mps
  {
    cdr >> ros_message->max_linear_speed_mps;
  }

  // Field name: max_angular_speed_rad_s
  {
    cdr >> ros_message->max_angular_speed_rad_s;
  }

  // Field name: timeout_ms
  {
    cdr >> ros_message->timeout_ms;
  }

  return true;
}  // NOLINT(readability/fn_size)


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t get_serialized_size_chassis_interfaces__msg__RelativeMove(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _RelativeMove__ros_msg_type * ros_message = static_cast<const _RelativeMove__ros_msg_type *>(untyped_ros_message);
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

  // Field name: dx_m
  {
    size_t item_size = sizeof(ros_message->dx_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: dy_m
  {
    size_t item_size = sizeof(ros_message->dy_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: dyaw_rad
  {
    size_t item_size = sizeof(ros_message->dyaw_rad);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: max_linear_speed_mps
  {
    size_t item_size = sizeof(ros_message->max_linear_speed_mps);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: max_angular_speed_rad_s
  {
    size_t item_size = sizeof(ros_message->max_angular_speed_rad_s);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: timeout_ms
  {
    size_t item_size = sizeof(ros_message->timeout_ms);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t max_serialized_size_chassis_interfaces__msg__RelativeMove(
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

  // Field name: dx_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: dy_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: dyaw_rad
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: max_linear_speed_mps
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: max_angular_speed_rad_s
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: timeout_ms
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
    using DataType = chassis_interfaces__msg__RelativeMove;
    is_plain =
      (
      offsetof(DataType, timeout_ms) +
      last_member_size
      ) == ret_val;
  }
  return ret_val;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
bool cdr_serialize_key_chassis_interfaces__msg__RelativeMove(
  const chassis_interfaces__msg__RelativeMove * ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Field name: request_id
  {
    cdr << ros_message->request_id;
  }

  // Field name: dx_m
  {
    cdr << ros_message->dx_m;
  }

  // Field name: dy_m
  {
    cdr << ros_message->dy_m;
  }

  // Field name: dyaw_rad
  {
    cdr << ros_message->dyaw_rad;
  }

  // Field name: max_linear_speed_mps
  {
    cdr << ros_message->max_linear_speed_mps;
  }

  // Field name: max_angular_speed_rad_s
  {
    cdr << ros_message->max_angular_speed_rad_s;
  }

  // Field name: timeout_ms
  {
    cdr << ros_message->timeout_ms;
  }

  return true;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t get_serialized_size_key_chassis_interfaces__msg__RelativeMove(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _RelativeMove__ros_msg_type * ros_message = static_cast<const _RelativeMove__ros_msg_type *>(untyped_ros_message);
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

  // Field name: dx_m
  {
    size_t item_size = sizeof(ros_message->dx_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: dy_m
  {
    size_t item_size = sizeof(ros_message->dy_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: dyaw_rad
  {
    size_t item_size = sizeof(ros_message->dyaw_rad);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: max_linear_speed_mps
  {
    size_t item_size = sizeof(ros_message->max_linear_speed_mps);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: max_angular_speed_rad_s
  {
    size_t item_size = sizeof(ros_message->max_angular_speed_rad_s);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: timeout_ms
  {
    size_t item_size = sizeof(ros_message->timeout_ms);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_chassis_interfaces
size_t max_serialized_size_key_chassis_interfaces__msg__RelativeMove(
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

  // Field name: dx_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: dy_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: dyaw_rad
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: max_linear_speed_mps
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: max_angular_speed_rad_s
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: timeout_ms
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
    using DataType = chassis_interfaces__msg__RelativeMove;
    is_plain =
      (
      offsetof(DataType, timeout_ms) +
      last_member_size
      ) == ret_val;
  }
  return ret_val;
}


static bool _RelativeMove__cdr_serialize(
  const void * untyped_ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  const chassis_interfaces__msg__RelativeMove * ros_message = static_cast<const chassis_interfaces__msg__RelativeMove *>(untyped_ros_message);
  (void)ros_message;
  return cdr_serialize_chassis_interfaces__msg__RelativeMove(ros_message, cdr);
}

static bool _RelativeMove__cdr_deserialize(
  eprosima::fastcdr::Cdr & cdr,
  void * untyped_ros_message)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  chassis_interfaces__msg__RelativeMove * ros_message = static_cast<chassis_interfaces__msg__RelativeMove *>(untyped_ros_message);
  (void)ros_message;
  return cdr_deserialize_chassis_interfaces__msg__RelativeMove(cdr, ros_message);
}

static uint32_t _RelativeMove__get_serialized_size(const void * untyped_ros_message)
{
  return static_cast<uint32_t>(
    get_serialized_size_chassis_interfaces__msg__RelativeMove(
      untyped_ros_message, 0));
}

static size_t _RelativeMove__max_serialized_size(char & bounds_info)
{
  bool full_bounded;
  bool is_plain;
  size_t ret_val;

  ret_val = max_serialized_size_chassis_interfaces__msg__RelativeMove(
    full_bounded, is_plain, 0);

  bounds_info =
    is_plain ? ROSIDL_TYPESUPPORT_FASTRTPS_PLAIN_TYPE :
    full_bounded ? ROSIDL_TYPESUPPORT_FASTRTPS_BOUNDED_TYPE : ROSIDL_TYPESUPPORT_FASTRTPS_UNBOUNDED_TYPE;
  return ret_val;
}


static message_type_support_callbacks_t __callbacks_RelativeMove = {
  "chassis_interfaces::msg",
  "RelativeMove",
  _RelativeMove__cdr_serialize,
  _RelativeMove__cdr_deserialize,
  _RelativeMove__get_serialized_size,
  _RelativeMove__max_serialized_size,
  nullptr
};

static rosidl_message_type_support_t _RelativeMove__type_support = {
  rosidl_typesupport_fastrtps_c__identifier,
  &__callbacks_RelativeMove,
  get_message_typesupport_handle_function,
  &chassis_interfaces__msg__RelativeMove__get_type_hash,
  &chassis_interfaces__msg__RelativeMove__get_type_description,
  &chassis_interfaces__msg__RelativeMove__get_type_description_sources,
};

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, chassis_interfaces, msg, RelativeMove)() {
  return &_RelativeMove__type_support;
}

#if defined(__cplusplus)
}
#endif

// generated from rosidl_typesupport_fastrtps_cpp/resource/idl__type_support.cpp.em
// with input from chassis_interfaces:msg/RelativeMove.idl
// generated code does not contain a copyright notice
#include "chassis_interfaces/msg/detail/relative_move__rosidl_typesupport_fastrtps_cpp.hpp"
#include "chassis_interfaces/msg/detail/relative_move__functions.h"
#include "chassis_interfaces/msg/detail/relative_move__struct.hpp"

#include <cstddef>
#include <limits>
#include <stdexcept>
#include <string>
#include "rosidl_typesupport_cpp/message_type_support.hpp"
#include "rosidl_typesupport_fastrtps_cpp/identifier.hpp"
#include "rosidl_typesupport_fastrtps_cpp/message_type_support.h"
#include "rosidl_typesupport_fastrtps_cpp/message_type_support_decl.hpp"
#include "rosidl_typesupport_fastrtps_cpp/serialization_helpers.hpp"
#include "rosidl_typesupport_fastrtps_cpp/wstring_conversion.hpp"
#include "fastcdr/Cdr.h"


// forward declaration of message dependencies and their conversion functions

namespace chassis_interfaces
{

namespace msg
{

namespace typesupport_fastrtps_cpp
{


bool
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_chassis_interfaces
cdr_serialize(
  const chassis_interfaces::msg::RelativeMove & ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Member: request_id
  cdr << ros_message.request_id;

  // Member: dx_m
  cdr << ros_message.dx_m;

  // Member: dy_m
  cdr << ros_message.dy_m;

  // Member: dyaw_rad
  cdr << ros_message.dyaw_rad;

  // Member: max_linear_speed_mps
  cdr << ros_message.max_linear_speed_mps;

  // Member: max_angular_speed_rad_s
  cdr << ros_message.max_angular_speed_rad_s;

  // Member: timeout_ms
  cdr << ros_message.timeout_ms;

  return true;
}

bool
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_chassis_interfaces
cdr_deserialize(
  eprosima::fastcdr::Cdr & cdr,
  chassis_interfaces::msg::RelativeMove & ros_message)
{
  // Member: request_id
  cdr >> ros_message.request_id;

  // Member: dx_m
  cdr >> ros_message.dx_m;

  // Member: dy_m
  cdr >> ros_message.dy_m;

  // Member: dyaw_rad
  cdr >> ros_message.dyaw_rad;

  // Member: max_linear_speed_mps
  cdr >> ros_message.max_linear_speed_mps;

  // Member: max_angular_speed_rad_s
  cdr >> ros_message.max_angular_speed_rad_s;

  // Member: timeout_ms
  cdr >> ros_message.timeout_ms;

  return true;
}  // NOLINT(readability/fn_size)


size_t
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_chassis_interfaces
get_serialized_size(
  const chassis_interfaces::msg::RelativeMove & ros_message,
  size_t current_alignment)
{
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // Member: request_id
  {
    size_t item_size = sizeof(ros_message.request_id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: dx_m
  {
    size_t item_size = sizeof(ros_message.dx_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: dy_m
  {
    size_t item_size = sizeof(ros_message.dy_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: dyaw_rad
  {
    size_t item_size = sizeof(ros_message.dyaw_rad);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: max_linear_speed_mps
  {
    size_t item_size = sizeof(ros_message.max_linear_speed_mps);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: max_angular_speed_rad_s
  {
    size_t item_size = sizeof(ros_message.max_angular_speed_rad_s);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: timeout_ms
  {
    size_t item_size = sizeof(ros_message.timeout_ms);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}


size_t
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_chassis_interfaces
max_serialized_size_RelativeMove(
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

  // Member: request_id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }
  // Member: dx_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }
  // Member: dy_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }
  // Member: dyaw_rad
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }
  // Member: max_linear_speed_mps
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }
  // Member: max_angular_speed_rad_s
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }
  // Member: timeout_ms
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
    using DataType = chassis_interfaces::msg::RelativeMove;
    is_plain =
      (
      offsetof(DataType, timeout_ms) +
      last_member_size
      ) == ret_val;
  }

  return ret_val;
}

bool
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_chassis_interfaces
cdr_serialize_key(
  const chassis_interfaces::msg::RelativeMove & ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Member: request_id
  cdr << ros_message.request_id;

  // Member: dx_m
  cdr << ros_message.dx_m;

  // Member: dy_m
  cdr << ros_message.dy_m;

  // Member: dyaw_rad
  cdr << ros_message.dyaw_rad;

  // Member: max_linear_speed_mps
  cdr << ros_message.max_linear_speed_mps;

  // Member: max_angular_speed_rad_s
  cdr << ros_message.max_angular_speed_rad_s;

  // Member: timeout_ms
  cdr << ros_message.timeout_ms;

  return true;
}

size_t
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_chassis_interfaces
get_serialized_size_key(
  const chassis_interfaces::msg::RelativeMove & ros_message,
  size_t current_alignment)
{
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // Member: request_id
  {
    size_t item_size = sizeof(ros_message.request_id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: dx_m
  {
    size_t item_size = sizeof(ros_message.dx_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: dy_m
  {
    size_t item_size = sizeof(ros_message.dy_m);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: dyaw_rad
  {
    size_t item_size = sizeof(ros_message.dyaw_rad);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: max_linear_speed_mps
  {
    size_t item_size = sizeof(ros_message.max_linear_speed_mps);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: max_angular_speed_rad_s
  {
    size_t item_size = sizeof(ros_message.max_angular_speed_rad_s);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Member: timeout_ms
  {
    size_t item_size = sizeof(ros_message.timeout_ms);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}

size_t
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_chassis_interfaces
max_serialized_size_key_RelativeMove(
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

  // Member: request_id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Member: dx_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Member: dy_m
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Member: dyaw_rad
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Member: max_linear_speed_mps
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Member: max_angular_speed_rad_s
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Member: timeout_ms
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
    using DataType = chassis_interfaces::msg::RelativeMove;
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
  auto typed_message =
    static_cast<const chassis_interfaces::msg::RelativeMove *>(
    untyped_ros_message);
  return cdr_serialize(*typed_message, cdr);
}

static bool _RelativeMove__cdr_deserialize(
  eprosima::fastcdr::Cdr & cdr,
  void * untyped_ros_message)
{
  auto typed_message =
    static_cast<chassis_interfaces::msg::RelativeMove *>(
    untyped_ros_message);
  return cdr_deserialize(cdr, *typed_message);
}

static uint32_t _RelativeMove__get_serialized_size(
  const void * untyped_ros_message)
{
  auto typed_message =
    static_cast<const chassis_interfaces::msg::RelativeMove *>(
    untyped_ros_message);
  return static_cast<uint32_t>(get_serialized_size(*typed_message, 0));
}

static size_t _RelativeMove__max_serialized_size(char & bounds_info)
{
  bool full_bounded;
  bool is_plain;
  size_t ret_val;

  ret_val = max_serialized_size_RelativeMove(full_bounded, is_plain, 0);

  bounds_info =
    is_plain ? ROSIDL_TYPESUPPORT_FASTRTPS_PLAIN_TYPE :
    full_bounded ? ROSIDL_TYPESUPPORT_FASTRTPS_BOUNDED_TYPE : ROSIDL_TYPESUPPORT_FASTRTPS_UNBOUNDED_TYPE;
  return ret_val;
}

static message_type_support_callbacks_t _RelativeMove__callbacks = {
  "chassis_interfaces::msg",
  "RelativeMove",
  _RelativeMove__cdr_serialize,
  _RelativeMove__cdr_deserialize,
  _RelativeMove__get_serialized_size,
  _RelativeMove__max_serialized_size,
  nullptr
};

static rosidl_message_type_support_t _RelativeMove__handle = {
  rosidl_typesupport_fastrtps_cpp::typesupport_identifier,
  &_RelativeMove__callbacks,
  get_message_typesupport_handle_function,
  &chassis_interfaces__msg__RelativeMove__get_type_hash,
  &chassis_interfaces__msg__RelativeMove__get_type_description,
  &chassis_interfaces__msg__RelativeMove__get_type_description_sources,
};

}  // namespace typesupport_fastrtps_cpp

}  // namespace msg

}  // namespace chassis_interfaces

namespace rosidl_typesupport_fastrtps_cpp
{

template<>
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_EXPORT_chassis_interfaces
const rosidl_message_type_support_t *
get_message_type_support_handle<chassis_interfaces::msg::RelativeMove>()
{
  return &chassis_interfaces::msg::typesupport_fastrtps_cpp::_RelativeMove__handle;
}

}  // namespace rosidl_typesupport_fastrtps_cpp

#ifdef __cplusplus
extern "C"
{
#endif

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_cpp, chassis_interfaces, msg, RelativeMove)() {
  return &chassis_interfaces::msg::typesupport_fastrtps_cpp::_RelativeMove__handle;
}

#ifdef __cplusplus
}
#endif

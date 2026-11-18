// generated from rosidl_typesupport_introspection_cpp/resource/idl__type_support.cpp.em
// with input from chassis_interfaces:msg/ServoCommand.idl
// generated code does not contain a copyright notice

#include "array"
#include "cstddef"
#include "string"
#include "vector"
#include "rosidl_runtime_c/message_type_support_struct.h"
#include "rosidl_typesupport_cpp/message_type_support.hpp"
#include "rosidl_typesupport_interface/macros.h"
#include "chassis_interfaces/msg/detail/servo_command__functions.h"
#include "chassis_interfaces/msg/detail/servo_command__struct.hpp"
#include "rosidl_typesupport_introspection_cpp/field_types.hpp"
#include "rosidl_typesupport_introspection_cpp/identifier.hpp"
#include "rosidl_typesupport_introspection_cpp/message_introspection.hpp"
#include "rosidl_typesupport_introspection_cpp/message_type_support_decl.hpp"
#include "rosidl_typesupport_introspection_cpp/visibility_control.h"

namespace chassis_interfaces
{

namespace msg
{

namespace rosidl_typesupport_introspection_cpp
{

void ServoCommand_init_function(
  void * message_memory, rosidl_runtime_cpp::MessageInitialization _init)
{
  new (message_memory) chassis_interfaces::msg::ServoCommand(_init);
}

void ServoCommand_fini_function(void * message_memory)
{
  auto typed_message = static_cast<chassis_interfaces::msg::ServoCommand *>(message_memory);
  typed_message->~ServoCommand();
}

static const ::rosidl_typesupport_introspection_cpp::MessageMember ServoCommand_message_member_array[4] = {
  {
    "request_id",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_UINT32,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces::msg::ServoCommand, request_id),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "servo_id",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces::msg::ServoCommand, servo_id),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "angle_deg",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_UINT16,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces::msg::ServoCommand, angle_deg),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "speed_deg_s",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces::msg::ServoCommand, speed_deg_s),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  }
};

static const ::rosidl_typesupport_introspection_cpp::MessageMembers ServoCommand_message_members = {
  "chassis_interfaces::msg",  // message namespace
  "ServoCommand",  // message name
  4,  // number of fields
  sizeof(chassis_interfaces::msg::ServoCommand),
  false,  // has_any_key_member_
  ServoCommand_message_member_array,  // message members
  ServoCommand_init_function,  // function to initialize message memory (memory has to be allocated)
  ServoCommand_fini_function  // function to terminate message instance (will not free memory)
};

static const rosidl_message_type_support_t ServoCommand_message_type_support_handle = {
  ::rosidl_typesupport_introspection_cpp::typesupport_identifier,
  &ServoCommand_message_members,
  get_message_typesupport_handle_function,
  &chassis_interfaces__msg__ServoCommand__get_type_hash,
  &chassis_interfaces__msg__ServoCommand__get_type_description,
  &chassis_interfaces__msg__ServoCommand__get_type_description_sources,
};

}  // namespace rosidl_typesupport_introspection_cpp

}  // namespace msg

}  // namespace chassis_interfaces


namespace rosidl_typesupport_introspection_cpp
{

template<>
ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
get_message_type_support_handle<chassis_interfaces::msg::ServoCommand>()
{
  return &::chassis_interfaces::msg::rosidl_typesupport_introspection_cpp::ServoCommand_message_type_support_handle;
}

}  // namespace rosidl_typesupport_introspection_cpp

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_cpp, chassis_interfaces, msg, ServoCommand)() {
  return &::chassis_interfaces::msg::rosidl_typesupport_introspection_cpp::ServoCommand_message_type_support_handle;
}

#ifdef __cplusplus
}
#endif

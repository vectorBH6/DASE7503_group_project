// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from chassis_interfaces:msg/ServoStatus.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "chassis_interfaces/msg/detail/servo_status__rosidl_typesupport_introspection_c.h"
#include "chassis_interfaces/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "chassis_interfaces/msg/detail/servo_status__functions.h"
#include "chassis_interfaces/msg/detail/servo_status__struct.h"


#ifdef __cplusplus
extern "C"
{
#endif

void chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  chassis_interfaces__msg__ServoStatus__init(message_memory);
}

void chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_fini_function(void * message_memory)
{
  chassis_interfaces__msg__ServoStatus__fini(message_memory);
}

static rosidl_typesupport_introspection_c__MessageMember chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_message_member_array[6] = {
  {
    "request_id",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT32,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ServoStatus, request_id),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "servo_id",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ServoStatus, servo_id),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "angle_deg",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT16,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ServoStatus, angle_deg),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "pulse_us",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT32,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ServoStatus, pulse_us),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "accepted",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_BOOLEAN,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ServoStatus, accepted),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "error_code",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_INT32,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ServoStatus, error_code),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_message_members = {
  "chassis_interfaces__msg",  // message namespace
  "ServoStatus",  // message name
  6,  // number of fields
  sizeof(chassis_interfaces__msg__ServoStatus),
  false,  // has_any_key_member_
  chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_message_member_array,  // message members
  chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_init_function,  // function to initialize message memory (memory has to be allocated)
  chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_message_type_support_handle = {
  0,
  &chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_message_members,
  get_message_typesupport_handle_function,
  &chassis_interfaces__msg__ServoStatus__get_type_hash,
  &chassis_interfaces__msg__ServoStatus__get_type_description,
  &chassis_interfaces__msg__ServoStatus__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_chassis_interfaces
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, chassis_interfaces, msg, ServoStatus)() {
  if (!chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_message_type_support_handle.typesupport_identifier) {
    chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &chassis_interfaces__msg__ServoStatus__rosidl_typesupport_introspection_c__ServoStatus_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif

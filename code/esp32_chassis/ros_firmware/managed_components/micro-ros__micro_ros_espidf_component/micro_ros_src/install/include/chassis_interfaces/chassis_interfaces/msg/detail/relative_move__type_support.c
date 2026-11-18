// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from chassis_interfaces:msg/RelativeMove.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "chassis_interfaces/msg/detail/relative_move__rosidl_typesupport_introspection_c.h"
#include "chassis_interfaces/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "chassis_interfaces/msg/detail/relative_move__functions.h"
#include "chassis_interfaces/msg/detail/relative_move__struct.h"


#ifdef __cplusplus
extern "C"
{
#endif

void chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  chassis_interfaces__msg__RelativeMove__init(message_memory);
}

void chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_fini_function(void * message_memory)
{
  chassis_interfaces__msg__RelativeMove__fini(message_memory);
}

static rosidl_typesupport_introspection_c__MessageMember chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_message_member_array[7] = {
  {
    "request_id",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT32,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__RelativeMove, request_id),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "dx_m",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__RelativeMove, dx_m),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "dy_m",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__RelativeMove, dy_m),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "dyaw_rad",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__RelativeMove, dyaw_rad),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "max_linear_speed_mps",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__RelativeMove, max_linear_speed_mps),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "max_angular_speed_rad_s",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__RelativeMove, max_angular_speed_rad_s),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "timeout_ms",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT32,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__RelativeMove, timeout_ms),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_message_members = {
  "chassis_interfaces__msg",  // message namespace
  "RelativeMove",  // message name
  7,  // number of fields
  sizeof(chassis_interfaces__msg__RelativeMove),
  false,  // has_any_key_member_
  chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_message_member_array,  // message members
  chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_init_function,  // function to initialize message memory (memory has to be allocated)
  chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_message_type_support_handle = {
  0,
  &chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_message_members,
  get_message_typesupport_handle_function,
  &chassis_interfaces__msg__RelativeMove__get_type_hash,
  &chassis_interfaces__msg__RelativeMove__get_type_description,
  &chassis_interfaces__msg__RelativeMove__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_chassis_interfaces
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, chassis_interfaces, msg, RelativeMove)() {
  if (!chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_message_type_support_handle.typesupport_identifier) {
    chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &chassis_interfaces__msg__RelativeMove__rosidl_typesupport_introspection_c__RelativeMove_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif

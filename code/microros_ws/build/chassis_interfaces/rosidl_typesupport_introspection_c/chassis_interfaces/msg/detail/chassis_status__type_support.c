// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from chassis_interfaces:msg/ChassisStatus.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "chassis_interfaces/msg/detail/chassis_status__rosidl_typesupport_introspection_c.h"
#include "chassis_interfaces/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "chassis_interfaces/msg/detail/chassis_status__functions.h"
#include "chassis_interfaces/msg/detail/chassis_status__struct.h"


#ifdef __cplusplus
extern "C"
{
#endif

void chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  chassis_interfaces__msg__ChassisStatus__init(message_memory);
}

void chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_fini_function(void * message_memory)
{
  chassis_interfaces__msg__ChassisStatus__fini(message_memory);
}

size_t chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__size_function__ChassisStatus__wheel_target_mps(
  const void * untyped_member)
{
  (void)untyped_member;
  return 4;
}

const void * chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_target_mps(
  const void * untyped_member, size_t index)
{
  const float * member =
    (const float *)(untyped_member);
  return &member[index];
}

void * chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_target_mps(
  void * untyped_member, size_t index)
{
  float * member =
    (float *)(untyped_member);
  return &member[index];
}

void chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__fetch_function__ChassisStatus__wheel_target_mps(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const float * item =
    ((const float *)
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_target_mps(untyped_member, index));
  float * value =
    (float *)(untyped_value);
  *value = *item;
}

void chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__assign_function__ChassisStatus__wheel_target_mps(
  void * untyped_member, size_t index, const void * untyped_value)
{
  float * item =
    ((float *)
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_target_mps(untyped_member, index));
  const float * value =
    (const float *)(untyped_value);
  *item = *value;
}

size_t chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__size_function__ChassisStatus__wheel_measured_mps(
  const void * untyped_member)
{
  (void)untyped_member;
  return 4;
}

const void * chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_measured_mps(
  const void * untyped_member, size_t index)
{
  const float * member =
    (const float *)(untyped_member);
  return &member[index];
}

void * chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_measured_mps(
  void * untyped_member, size_t index)
{
  float * member =
    (float *)(untyped_member);
  return &member[index];
}

void chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__fetch_function__ChassisStatus__wheel_measured_mps(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const float * item =
    ((const float *)
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_measured_mps(untyped_member, index));
  float * value =
    (float *)(untyped_value);
  *value = *item;
}

void chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__assign_function__ChassisStatus__wheel_measured_mps(
  void * untyped_member, size_t index, const void * untyped_value)
{
  float * item =
    ((float *)
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_measured_mps(untyped_member, index));
  const float * value =
    (const float *)(untyped_value);
  *item = *value;
}

size_t chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__size_function__ChassisStatus__wheel_duty(
  const void * untyped_member)
{
  (void)untyped_member;
  return 4;
}

const void * chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_duty(
  const void * untyped_member, size_t index)
{
  const float * member =
    (const float *)(untyped_member);
  return &member[index];
}

void * chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_duty(
  void * untyped_member, size_t index)
{
  float * member =
    (float *)(untyped_member);
  return &member[index];
}

void chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__fetch_function__ChassisStatus__wheel_duty(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const float * item =
    ((const float *)
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_duty(untyped_member, index));
  float * value =
    (float *)(untyped_value);
  *value = *item;
}

void chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__assign_function__ChassisStatus__wheel_duty(
  void * untyped_member, size_t index, const void * untyped_value)
{
  float * item =
    ((float *)
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_duty(untyped_member, index));
  const float * value =
    (const float *)(untyped_value);
  *item = *value;
}

size_t chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__size_function__ChassisStatus__wheel_encoder_count(
  const void * untyped_member)
{
  (void)untyped_member;
  return 4;
}

const void * chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_encoder_count(
  const void * untyped_member, size_t index)
{
  const int32_t * member =
    (const int32_t *)(untyped_member);
  return &member[index];
}

void * chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_encoder_count(
  void * untyped_member, size_t index)
{
  int32_t * member =
    (int32_t *)(untyped_member);
  return &member[index];
}

void chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__fetch_function__ChassisStatus__wheel_encoder_count(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const int32_t * item =
    ((const int32_t *)
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_encoder_count(untyped_member, index));
  int32_t * value =
    (int32_t *)(untyped_value);
  *value = *item;
}

void chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__assign_function__ChassisStatus__wheel_encoder_count(
  void * untyped_member, size_t index, const void * untyped_value)
{
  int32_t * item =
    ((int32_t *)
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_encoder_count(untyped_member, index));
  const int32_t * value =
    (const int32_t *)(untyped_value);
  *item = *value;
}

static rosidl_typesupport_introspection_c__MessageMember chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_message_member_array[20] = {
  {
    "last_command_id",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT32,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, last_command_id),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "last_command_result",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, last_command_result),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "last_command_error",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_INT32,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, last_command_error),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "action_id",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT32,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, action_id),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "action_state",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, action_state),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "fault",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, fault),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "emergency_stopped",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_BOOLEAN,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, emergency_stopped),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "remaining_x_m",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, remaining_x_m),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "remaining_y_m",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, remaining_y_m),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "remaining_yaw_rad",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, remaining_yaw_rad),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "x_m",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, x_m),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "y_m",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, y_m),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "yaw_rad",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, yaw_rad),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "vx_mps",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, vx_mps),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "vy_mps",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, vy_mps),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "wz_rad_s",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, wz_rad_s),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "wheel_target_mps",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    true,  // is array
    4,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, wheel_target_mps),  // bytes offset in struct
    NULL,  // default value
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__size_function__ChassisStatus__wheel_target_mps,  // size() function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_target_mps,  // get_const(index) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_target_mps,  // get(index) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__fetch_function__ChassisStatus__wheel_target_mps,  // fetch(index, &value) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__assign_function__ChassisStatus__wheel_target_mps,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "wheel_measured_mps",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    true,  // is array
    4,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, wheel_measured_mps),  // bytes offset in struct
    NULL,  // default value
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__size_function__ChassisStatus__wheel_measured_mps,  // size() function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_measured_mps,  // get_const(index) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_measured_mps,  // get(index) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__fetch_function__ChassisStatus__wheel_measured_mps,  // fetch(index, &value) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__assign_function__ChassisStatus__wheel_measured_mps,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "wheel_duty",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    true,  // is array
    4,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, wheel_duty),  // bytes offset in struct
    NULL,  // default value
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__size_function__ChassisStatus__wheel_duty,  // size() function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_duty,  // get_const(index) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_duty,  // get(index) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__fetch_function__ChassisStatus__wheel_duty,  // fetch(index, &value) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__assign_function__ChassisStatus__wheel_duty,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "wheel_encoder_count",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_INT32,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    true,  // is array
    4,  // array size
    false,  // is upper bound
    offsetof(chassis_interfaces__msg__ChassisStatus, wheel_encoder_count),  // bytes offset in struct
    NULL,  // default value
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__size_function__ChassisStatus__wheel_encoder_count,  // size() function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_const_function__ChassisStatus__wheel_encoder_count,  // get_const(index) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__get_function__ChassisStatus__wheel_encoder_count,  // get(index) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__fetch_function__ChassisStatus__wheel_encoder_count,  // fetch(index, &value) function pointer
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__assign_function__ChassisStatus__wheel_encoder_count,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_message_members = {
  "chassis_interfaces__msg",  // message namespace
  "ChassisStatus",  // message name
  20,  // number of fields
  sizeof(chassis_interfaces__msg__ChassisStatus),
  false,  // has_any_key_member_
  chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_message_member_array,  // message members
  chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_init_function,  // function to initialize message memory (memory has to be allocated)
  chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_message_type_support_handle = {
  0,
  &chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_message_members,
  get_message_typesupport_handle_function,
  &chassis_interfaces__msg__ChassisStatus__get_type_hash,
  &chassis_interfaces__msg__ChassisStatus__get_type_description,
  &chassis_interfaces__msg__ChassisStatus__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_chassis_interfaces
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, chassis_interfaces, msg, ChassisStatus)() {
  if (!chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_message_type_support_handle.typesupport_identifier) {
    chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &chassis_interfaces__msg__ChassisStatus__rosidl_typesupport_introspection_c__ChassisStatus_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif

// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from chassis_interfaces:msg/ServoStatus.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/servo_status.h"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__SERVO_STATUS__STRUCT_H_
#define CHASSIS_INTERFACES__MSG__DETAIL__SERVO_STATUS__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Constants defined in the message

/// Struct defined in msg/ServoStatus in the package chassis_interfaces.
typedef struct chassis_interfaces__msg__ServoStatus
{
  uint32_t request_id;
  uint8_t servo_id;
  uint16_t angle_deg;
  uint32_t pulse_us;
  bool accepted;
  int32_t error_code;
} chassis_interfaces__msg__ServoStatus;

// Struct for a sequence of chassis_interfaces__msg__ServoStatus.
typedef struct chassis_interfaces__msg__ServoStatus__Sequence
{
  chassis_interfaces__msg__ServoStatus * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} chassis_interfaces__msg__ServoStatus__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__SERVO_STATUS__STRUCT_H_

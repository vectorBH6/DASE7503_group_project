// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from chassis_interfaces:msg/ServoCommand.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/servo_command.h"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__SERVO_COMMAND__STRUCT_H_
#define CHASSIS_INTERFACES__MSG__DETAIL__SERVO_COMMAND__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Constants defined in the message

/// Struct defined in msg/ServoCommand in the package chassis_interfaces.
/**
  * Servo IDs: 1=S1 GPIO8, 2=S2. MG996R calibrated 0..180 degrees.
 */
typedef struct chassis_interfaces__msg__ServoCommand
{
  uint32_t request_id;
  uint8_t servo_id;
  uint16_t angle_deg;
  /// Maximum commanded speed; valid range 1..180 deg/s.
  float speed_deg_s;
} chassis_interfaces__msg__ServoCommand;

// Struct for a sequence of chassis_interfaces__msg__ServoCommand.
typedef struct chassis_interfaces__msg__ServoCommand__Sequence
{
  chassis_interfaces__msg__ServoCommand * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} chassis_interfaces__msg__ServoCommand__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__SERVO_COMMAND__STRUCT_H_

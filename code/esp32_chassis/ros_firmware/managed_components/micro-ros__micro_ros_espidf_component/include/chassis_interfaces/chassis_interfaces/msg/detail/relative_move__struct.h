// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from chassis_interfaces:msg/RelativeMove.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/relative_move.h"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__STRUCT_H_
#define CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Constants defined in the message

/// Struct defined in msg/RelativeMove in the package chassis_interfaces.
/**
  * One non-blocking relative pose command in the chassis frame at start.
  * Positive X forward, positive Y left, positive yaw counter-clockwise.
  * The sender must use nonzero, increasing request_id values after each ESP boot.
 */
typedef struct chassis_interfaces__msg__RelativeMove
{
  uint32_t request_id;
  float dx_m;
  float dy_m;
  float dyaw_rad;
  float max_linear_speed_mps;
  float max_angular_speed_rad_s;
  uint32_t timeout_ms;
} chassis_interfaces__msg__RelativeMove;

// Struct for a sequence of chassis_interfaces__msg__RelativeMove.
typedef struct chassis_interfaces__msg__RelativeMove__Sequence
{
  chassis_interfaces__msg__RelativeMove * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} chassis_interfaces__msg__RelativeMove__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__STRUCT_H_

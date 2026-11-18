// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from chassis_interfaces:msg/ChassisStatus.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/chassis_status.h"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__STRUCT_H_
#define CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Constants defined in the message

/// Constant 'COMMAND_NONE'.
enum
{
  chassis_interfaces__msg__ChassisStatus__COMMAND_NONE = 0
};

/// Constant 'COMMAND_ACCEPTED'.
enum
{
  chassis_interfaces__msg__ChassisStatus__COMMAND_ACCEPTED = 1
};

/// Constant 'COMMAND_REJECTED'.
enum
{
  chassis_interfaces__msg__ChassisStatus__COMMAND_REJECTED = 2
};

/// Constant 'ACTION_IDLE'.
enum
{
  chassis_interfaces__msg__ChassisStatus__ACTION_IDLE = 0
};

/// Constant 'ACTION_RUNNING'.
enum
{
  chassis_interfaces__msg__ChassisStatus__ACTION_RUNNING = 1
};

/// Constant 'ACTION_SUCCEEDED'.
enum
{
  chassis_interfaces__msg__ChassisStatus__ACTION_SUCCEEDED = 2
};

/// Constant 'ACTION_CANCELLED'.
enum
{
  chassis_interfaces__msg__ChassisStatus__ACTION_CANCELLED = 3
};

/// Constant 'ACTION_TIMED_OUT'.
enum
{
  chassis_interfaces__msg__ChassisStatus__ACTION_TIMED_OUT = 4
};

/// Constant 'ACTION_FAULT'.
enum
{
  chassis_interfaces__msg__ChassisStatus__ACTION_FAULT = 5
};

/// Constant 'FAULT_NONE'.
enum
{
  chassis_interfaces__msg__ChassisStatus__FAULT_NONE = 0
};

/// Constant 'FAULT_ENCODER_READ'.
enum
{
  chassis_interfaces__msg__ChassisStatus__FAULT_ENCODER_READ = 1
};

/// Constant 'FAULT_MOTOR_OUTPUT'.
enum
{
  chassis_interfaces__msg__ChassisStatus__FAULT_MOTOR_OUTPUT = 2
};

/// Struct defined in msg/ChassisStatus in the package chassis_interfaces.
typedef struct chassis_interfaces__msg__ChassisStatus
{
  /// Last received relative-move request and its admission result.
  uint32_t last_command_id;
  uint8_t last_command_result;
  int32_t last_command_error;
  /// Last accepted action and its current or terminal result.
  uint32_t action_id;
  uint8_t action_state;
  uint8_t fault;
  bool emergency_stopped;
  float remaining_x_m;
  float remaining_y_m;
  float remaining_yaw_rad;
  /// Encoder-derived pose and body velocity; yaw is unwrapped.
  double x_m;
  double y_m;
  double yaw_rad;
  float vx_mps;
  float vy_mps;
  float wz_rad_s;
  /// M1 front-left, M2 rear-left, M3 front-right, M4 rear-right.
  float wheel_target_mps[4];
  float wheel_measured_mps[4];
  float wheel_duty[4];
  int32_t wheel_encoder_count[4];
} chassis_interfaces__msg__ChassisStatus;

// Struct for a sequence of chassis_interfaces__msg__ChassisStatus.
typedef struct chassis_interfaces__msg__ChassisStatus__Sequence
{
  chassis_interfaces__msg__ChassisStatus * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} chassis_interfaces__msg__ChassisStatus__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__STRUCT_H_

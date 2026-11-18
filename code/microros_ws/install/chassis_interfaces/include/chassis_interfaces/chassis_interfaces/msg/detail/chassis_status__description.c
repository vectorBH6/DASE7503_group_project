// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from chassis_interfaces:msg/ChassisStatus.idl
// generated code does not contain a copyright notice

#include "chassis_interfaces/msg/detail/chassis_status__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_chassis_interfaces
const rosidl_type_hash_t *
chassis_interfaces__msg__ChassisStatus__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x9c, 0xe3, 0x27, 0x48, 0x08, 0x62, 0x56, 0xd1,
      0x1c, 0x44, 0x79, 0x25, 0xec, 0x2f, 0x98, 0x01,
      0xc5, 0xcc, 0x34, 0x41, 0x2e, 0xf4, 0xa1, 0x32,
      0x7d, 0xbf, 0xd4, 0x58, 0xf1, 0x50, 0x3e, 0x4b,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char chassis_interfaces__msg__ChassisStatus__TYPE_NAME[] = "chassis_interfaces/msg/ChassisStatus";

// Define type names, field names, and default values
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__last_command_id[] = "last_command_id";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__last_command_result[] = "last_command_result";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__last_command_error[] = "last_command_error";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__action_id[] = "action_id";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__action_state[] = "action_state";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__fault[] = "fault";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__emergency_stopped[] = "emergency_stopped";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__remaining_x_m[] = "remaining_x_m";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__remaining_y_m[] = "remaining_y_m";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__remaining_yaw_rad[] = "remaining_yaw_rad";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__x_m[] = "x_m";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__y_m[] = "y_m";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__yaw_rad[] = "yaw_rad";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__vx_mps[] = "vx_mps";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__vy_mps[] = "vy_mps";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__wz_rad_s[] = "wz_rad_s";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__wheel_target_mps[] = "wheel_target_mps";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__wheel_measured_mps[] = "wheel_measured_mps";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__wheel_duty[] = "wheel_duty";
static char chassis_interfaces__msg__ChassisStatus__FIELD_NAME__wheel_encoder_count[] = "wheel_encoder_count";

static rosidl_runtime_c__type_description__Field chassis_interfaces__msg__ChassisStatus__FIELDS[] = {
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__last_command_id, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__last_command_result, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__last_command_error, 18, 18},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__action_id, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__action_state, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__fault, 5, 5},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__emergency_stopped, 17, 17},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__remaining_x_m, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__remaining_y_m, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__remaining_yaw_rad, 17, 17},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__x_m, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__y_m, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__yaw_rad, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__vx_mps, 6, 6},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__vy_mps, 6, 6},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__wz_rad_s, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__wheel_target_mps, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT_ARRAY,
      4,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__wheel_measured_mps, 18, 18},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT_ARRAY,
      4,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__wheel_duty, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT_ARRAY,
      4,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ChassisStatus__FIELD_NAME__wheel_encoder_count, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32_ARRAY,
      4,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
chassis_interfaces__msg__ChassisStatus__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {chassis_interfaces__msg__ChassisStatus__TYPE_NAME, 36, 36},
      {chassis_interfaces__msg__ChassisStatus__FIELDS, 20, 20},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "uint8 COMMAND_NONE=0\n"
  "uint8 COMMAND_ACCEPTED=1\n"
  "uint8 COMMAND_REJECTED=2\n"
  "\n"
  "uint8 ACTION_IDLE=0\n"
  "uint8 ACTION_RUNNING=1\n"
  "uint8 ACTION_SUCCEEDED=2\n"
  "uint8 ACTION_CANCELLED=3\n"
  "uint8 ACTION_TIMED_OUT=4\n"
  "uint8 ACTION_FAULT=5\n"
  "\n"
  "uint8 FAULT_NONE=0\n"
  "uint8 FAULT_ENCODER_READ=1\n"
  "uint8 FAULT_MOTOR_OUTPUT=2\n"
  "\n"
  "# Last received relative-move request and its admission result.\n"
  "uint32 last_command_id\n"
  "uint8 last_command_result\n"
  "int32 last_command_error\n"
  "\n"
  "# Last accepted action and its current or terminal result.\n"
  "uint32 action_id\n"
  "uint8 action_state\n"
  "uint8 fault\n"
  "bool emergency_stopped\n"
  "float32 remaining_x_m\n"
  "float32 remaining_y_m\n"
  "float32 remaining_yaw_rad\n"
  "\n"
  "# Encoder-derived pose and body velocity; yaw is unwrapped.\n"
  "float64 x_m\n"
  "float64 y_m\n"
  "float64 yaw_rad\n"
  "float32 vx_mps\n"
  "float32 vy_mps\n"
  "float32 wz_rad_s\n"
  "\n"
  "# M1 front-left, M2 rear-left, M3 front-right, M4 rear-right.\n"
  "float32[4] wheel_target_mps\n"
  "float32[4] wheel_measured_mps\n"
  "float32[4] wheel_duty\n"
  "int32[4] wheel_encoder_count";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
chassis_interfaces__msg__ChassisStatus__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {chassis_interfaces__msg__ChassisStatus__TYPE_NAME, 36, 36},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 945, 945},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
chassis_interfaces__msg__ChassisStatus__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *chassis_interfaces__msg__ChassisStatus__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

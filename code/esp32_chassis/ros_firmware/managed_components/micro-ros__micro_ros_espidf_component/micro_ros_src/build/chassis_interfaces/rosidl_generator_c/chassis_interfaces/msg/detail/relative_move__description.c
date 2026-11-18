// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from chassis_interfaces:msg/RelativeMove.idl
// generated code does not contain a copyright notice

#include "chassis_interfaces/msg/detail/relative_move__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_chassis_interfaces
const rosidl_type_hash_t *
chassis_interfaces__msg__RelativeMove__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x8b, 0xd3, 0x07, 0x2a, 0xff, 0x42, 0xef, 0x87,
      0x0b, 0x63, 0x68, 0x1b, 0xae, 0x63, 0x16, 0xa8,
      0x0b, 0x99, 0x6e, 0x6d, 0xd1, 0x87, 0x83, 0x15,
      0xce, 0x1f, 0x6f, 0xab, 0xae, 0x8e, 0x6a, 0xbb,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char chassis_interfaces__msg__RelativeMove__TYPE_NAME[] = "chassis_interfaces/msg/RelativeMove";

// Define type names, field names, and default values
static char chassis_interfaces__msg__RelativeMove__FIELD_NAME__request_id[] = "request_id";
static char chassis_interfaces__msg__RelativeMove__FIELD_NAME__dx_m[] = "dx_m";
static char chassis_interfaces__msg__RelativeMove__FIELD_NAME__dy_m[] = "dy_m";
static char chassis_interfaces__msg__RelativeMove__FIELD_NAME__dyaw_rad[] = "dyaw_rad";
static char chassis_interfaces__msg__RelativeMove__FIELD_NAME__max_linear_speed_mps[] = "max_linear_speed_mps";
static char chassis_interfaces__msg__RelativeMove__FIELD_NAME__max_angular_speed_rad_s[] = "max_angular_speed_rad_s";
static char chassis_interfaces__msg__RelativeMove__FIELD_NAME__timeout_ms[] = "timeout_ms";

static rosidl_runtime_c__type_description__Field chassis_interfaces__msg__RelativeMove__FIELDS[] = {
  {
    {chassis_interfaces__msg__RelativeMove__FIELD_NAME__request_id, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__RelativeMove__FIELD_NAME__dx_m, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__RelativeMove__FIELD_NAME__dy_m, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__RelativeMove__FIELD_NAME__dyaw_rad, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__RelativeMove__FIELD_NAME__max_linear_speed_mps, 20, 20},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__RelativeMove__FIELD_NAME__max_angular_speed_rad_s, 23, 23},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__RelativeMove__FIELD_NAME__timeout_ms, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
chassis_interfaces__msg__RelativeMove__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {chassis_interfaces__msg__RelativeMove__TYPE_NAME, 35, 35},
      {chassis_interfaces__msg__RelativeMove__FIELDS, 7, 7},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "# One non-blocking relative pose command in the chassis frame at start.\n"
  "# Positive X forward, positive Y left, positive yaw counter-clockwise.\n"
  "# The sender must use nonzero, increasing request_id values after each ESP boot.\n"
  "uint32 request_id\n"
  "float32 dx_m\n"
  "float32 dy_m\n"
  "float32 dyaw_rad\n"
  "float32 max_linear_speed_mps\n"
  "float32 max_angular_speed_rad_s\n"
  "uint32 timeout_ms";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
chassis_interfaces__msg__RelativeMove__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {chassis_interfaces__msg__RelativeMove__TYPE_NAME, 35, 35},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 364, 364},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
chassis_interfaces__msg__RelativeMove__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *chassis_interfaces__msg__RelativeMove__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

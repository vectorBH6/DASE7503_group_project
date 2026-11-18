// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from chassis_interfaces:msg/ServoStatus.idl
// generated code does not contain a copyright notice

#include "chassis_interfaces/msg/detail/servo_status__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_chassis_interfaces
const rosidl_type_hash_t *
chassis_interfaces__msg__ServoStatus__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x47, 0xa2, 0x9f, 0x03, 0xe8, 0x11, 0xcd, 0xdb,
      0xdf, 0xc8, 0x1a, 0xb4, 0x46, 0x4b, 0x92, 0xbf,
      0x9e, 0x7e, 0x9e, 0xa3, 0xd5, 0x7b, 0xac, 0xb8,
      0xf2, 0x48, 0xfe, 0xdf, 0xd7, 0xca, 0x99, 0xd3,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char chassis_interfaces__msg__ServoStatus__TYPE_NAME[] = "chassis_interfaces/msg/ServoStatus";

// Define type names, field names, and default values
static char chassis_interfaces__msg__ServoStatus__FIELD_NAME__request_id[] = "request_id";
static char chassis_interfaces__msg__ServoStatus__FIELD_NAME__servo_id[] = "servo_id";
static char chassis_interfaces__msg__ServoStatus__FIELD_NAME__angle_deg[] = "angle_deg";
static char chassis_interfaces__msg__ServoStatus__FIELD_NAME__pulse_us[] = "pulse_us";
static char chassis_interfaces__msg__ServoStatus__FIELD_NAME__accepted[] = "accepted";
static char chassis_interfaces__msg__ServoStatus__FIELD_NAME__error_code[] = "error_code";

static rosidl_runtime_c__type_description__Field chassis_interfaces__msg__ServoStatus__FIELDS[] = {
  {
    {chassis_interfaces__msg__ServoStatus__FIELD_NAME__request_id, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ServoStatus__FIELD_NAME__servo_id, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ServoStatus__FIELD_NAME__angle_deg, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ServoStatus__FIELD_NAME__pulse_us, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ServoStatus__FIELD_NAME__accepted, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ServoStatus__FIELD_NAME__error_code, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
chassis_interfaces__msg__ServoStatus__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {chassis_interfaces__msg__ServoStatus__TYPE_NAME, 34, 34},
      {chassis_interfaces__msg__ServoStatus__FIELDS, 6, 6},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "uint32 request_id\n"
  "uint8 servo_id\n"
  "uint16 angle_deg\n"
  "uint32 pulse_us\n"
  "bool accepted\n"
  "int32 error_code";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
chassis_interfaces__msg__ServoStatus__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {chassis_interfaces__msg__ServoStatus__TYPE_NAME, 34, 34},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 97, 97},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
chassis_interfaces__msg__ServoStatus__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *chassis_interfaces__msg__ServoStatus__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

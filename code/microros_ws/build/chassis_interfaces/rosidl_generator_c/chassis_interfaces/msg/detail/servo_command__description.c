// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from chassis_interfaces:msg/ServoCommand.idl
// generated code does not contain a copyright notice

#include "chassis_interfaces/msg/detail/servo_command__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_chassis_interfaces
const rosidl_type_hash_t *
chassis_interfaces__msg__ServoCommand__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x31, 0x77, 0xe8, 0x09, 0x77, 0xe0, 0xc6, 0x71,
      0xdc, 0x41, 0x71, 0x73, 0x5b, 0x09, 0xe6, 0x2a,
      0x57, 0x0c, 0x3c, 0x5c, 0x47, 0x4c, 0xfa, 0xa0,
      0x22, 0xf1, 0x92, 0xe1, 0x1c, 0x11, 0x54, 0x9d,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char chassis_interfaces__msg__ServoCommand__TYPE_NAME[] = "chassis_interfaces/msg/ServoCommand";

// Define type names, field names, and default values
static char chassis_interfaces__msg__ServoCommand__FIELD_NAME__request_id[] = "request_id";
static char chassis_interfaces__msg__ServoCommand__FIELD_NAME__servo_id[] = "servo_id";
static char chassis_interfaces__msg__ServoCommand__FIELD_NAME__angle_deg[] = "angle_deg";
static char chassis_interfaces__msg__ServoCommand__FIELD_NAME__speed_deg_s[] = "speed_deg_s";

static rosidl_runtime_c__type_description__Field chassis_interfaces__msg__ServoCommand__FIELDS[] = {
  {
    {chassis_interfaces__msg__ServoCommand__FIELD_NAME__request_id, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ServoCommand__FIELD_NAME__servo_id, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ServoCommand__FIELD_NAME__angle_deg, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {chassis_interfaces__msg__ServoCommand__FIELD_NAME__speed_deg_s, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
chassis_interfaces__msg__ServoCommand__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {chassis_interfaces__msg__ServoCommand__TYPE_NAME, 35, 35},
      {chassis_interfaces__msg__ServoCommand__FIELDS, 4, 4},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "# Servo IDs: 1=S1 GPIO8, 2=S2. MG996R calibrated 0..180 degrees.\n"
  "uint32 request_id\n"
  "uint8 servo_id\n"
  "uint16 angle_deg\n"
  "float32 speed_deg_s # Maximum commanded speed; valid range 1..180 deg/s.";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
chassis_interfaces__msg__ServoCommand__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {chassis_interfaces__msg__ServoCommand__TYPE_NAME, 35, 35},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 188, 188},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
chassis_interfaces__msg__ServoCommand__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *chassis_interfaces__msg__ServoCommand__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

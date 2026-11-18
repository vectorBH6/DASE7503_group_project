// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from chassis_interfaces:msg/ChassisStatus.idl
// generated code does not contain a copyright notice
#include "chassis_interfaces/msg/detail/chassis_status__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


bool
chassis_interfaces__msg__ChassisStatus__init(chassis_interfaces__msg__ChassisStatus * msg)
{
  if (!msg) {
    return false;
  }
  // last_command_id
  // last_command_result
  // last_command_error
  // action_id
  // action_state
  // fault
  // emergency_stopped
  // remaining_x_m
  // remaining_y_m
  // remaining_yaw_rad
  // x_m
  // y_m
  // yaw_rad
  // vx_mps
  // vy_mps
  // wz_rad_s
  // wheel_target_mps
  // wheel_measured_mps
  // wheel_duty
  // wheel_encoder_count
  return true;
}

void
chassis_interfaces__msg__ChassisStatus__fini(chassis_interfaces__msg__ChassisStatus * msg)
{
  if (!msg) {
    return;
  }
  // last_command_id
  // last_command_result
  // last_command_error
  // action_id
  // action_state
  // fault
  // emergency_stopped
  // remaining_x_m
  // remaining_y_m
  // remaining_yaw_rad
  // x_m
  // y_m
  // yaw_rad
  // vx_mps
  // vy_mps
  // wz_rad_s
  // wheel_target_mps
  // wheel_measured_mps
  // wheel_duty
  // wheel_encoder_count
}

bool
chassis_interfaces__msg__ChassisStatus__are_equal(const chassis_interfaces__msg__ChassisStatus * lhs, const chassis_interfaces__msg__ChassisStatus * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // last_command_id
  if (lhs->last_command_id != rhs->last_command_id) {
    return false;
  }
  // last_command_result
  if (lhs->last_command_result != rhs->last_command_result) {
    return false;
  }
  // last_command_error
  if (lhs->last_command_error != rhs->last_command_error) {
    return false;
  }
  // action_id
  if (lhs->action_id != rhs->action_id) {
    return false;
  }
  // action_state
  if (lhs->action_state != rhs->action_state) {
    return false;
  }
  // fault
  if (lhs->fault != rhs->fault) {
    return false;
  }
  // emergency_stopped
  if (lhs->emergency_stopped != rhs->emergency_stopped) {
    return false;
  }
  // remaining_x_m
  if (lhs->remaining_x_m != rhs->remaining_x_m) {
    return false;
  }
  // remaining_y_m
  if (lhs->remaining_y_m != rhs->remaining_y_m) {
    return false;
  }
  // remaining_yaw_rad
  if (lhs->remaining_yaw_rad != rhs->remaining_yaw_rad) {
    return false;
  }
  // x_m
  if (lhs->x_m != rhs->x_m) {
    return false;
  }
  // y_m
  if (lhs->y_m != rhs->y_m) {
    return false;
  }
  // yaw_rad
  if (lhs->yaw_rad != rhs->yaw_rad) {
    return false;
  }
  // vx_mps
  if (lhs->vx_mps != rhs->vx_mps) {
    return false;
  }
  // vy_mps
  if (lhs->vy_mps != rhs->vy_mps) {
    return false;
  }
  // wz_rad_s
  if (lhs->wz_rad_s != rhs->wz_rad_s) {
    return false;
  }
  // wheel_target_mps
  for (size_t i = 0; i < 4; ++i) {
    if (lhs->wheel_target_mps[i] != rhs->wheel_target_mps[i]) {
      return false;
    }
  }
  // wheel_measured_mps
  for (size_t i = 0; i < 4; ++i) {
    if (lhs->wheel_measured_mps[i] != rhs->wheel_measured_mps[i]) {
      return false;
    }
  }
  // wheel_duty
  for (size_t i = 0; i < 4; ++i) {
    if (lhs->wheel_duty[i] != rhs->wheel_duty[i]) {
      return false;
    }
  }
  // wheel_encoder_count
  for (size_t i = 0; i < 4; ++i) {
    if (lhs->wheel_encoder_count[i] != rhs->wheel_encoder_count[i]) {
      return false;
    }
  }
  return true;
}

bool
chassis_interfaces__msg__ChassisStatus__copy(
  const chassis_interfaces__msg__ChassisStatus * input,
  chassis_interfaces__msg__ChassisStatus * output)
{
  if (!input || !output) {
    return false;
  }
  // last_command_id
  output->last_command_id = input->last_command_id;
  // last_command_result
  output->last_command_result = input->last_command_result;
  // last_command_error
  output->last_command_error = input->last_command_error;
  // action_id
  output->action_id = input->action_id;
  // action_state
  output->action_state = input->action_state;
  // fault
  output->fault = input->fault;
  // emergency_stopped
  output->emergency_stopped = input->emergency_stopped;
  // remaining_x_m
  output->remaining_x_m = input->remaining_x_m;
  // remaining_y_m
  output->remaining_y_m = input->remaining_y_m;
  // remaining_yaw_rad
  output->remaining_yaw_rad = input->remaining_yaw_rad;
  // x_m
  output->x_m = input->x_m;
  // y_m
  output->y_m = input->y_m;
  // yaw_rad
  output->yaw_rad = input->yaw_rad;
  // vx_mps
  output->vx_mps = input->vx_mps;
  // vy_mps
  output->vy_mps = input->vy_mps;
  // wz_rad_s
  output->wz_rad_s = input->wz_rad_s;
  // wheel_target_mps
  for (size_t i = 0; i < 4; ++i) {
    output->wheel_target_mps[i] = input->wheel_target_mps[i];
  }
  // wheel_measured_mps
  for (size_t i = 0; i < 4; ++i) {
    output->wheel_measured_mps[i] = input->wheel_measured_mps[i];
  }
  // wheel_duty
  for (size_t i = 0; i < 4; ++i) {
    output->wheel_duty[i] = input->wheel_duty[i];
  }
  // wheel_encoder_count
  for (size_t i = 0; i < 4; ++i) {
    output->wheel_encoder_count[i] = input->wheel_encoder_count[i];
  }
  return true;
}

chassis_interfaces__msg__ChassisStatus *
chassis_interfaces__msg__ChassisStatus__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__ChassisStatus * msg = (chassis_interfaces__msg__ChassisStatus *)allocator.allocate(sizeof(chassis_interfaces__msg__ChassisStatus), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(chassis_interfaces__msg__ChassisStatus));
  bool success = chassis_interfaces__msg__ChassisStatus__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
chassis_interfaces__msg__ChassisStatus__destroy(chassis_interfaces__msg__ChassisStatus * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    chassis_interfaces__msg__ChassisStatus__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
chassis_interfaces__msg__ChassisStatus__Sequence__init(chassis_interfaces__msg__ChassisStatus__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__ChassisStatus * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(chassis_interfaces__msg__ChassisStatus)) {
      return false;
    }
    data = (chassis_interfaces__msg__ChassisStatus *)allocator.zero_allocate(size, sizeof(chassis_interfaces__msg__ChassisStatus), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = chassis_interfaces__msg__ChassisStatus__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        chassis_interfaces__msg__ChassisStatus__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
chassis_interfaces__msg__ChassisStatus__Sequence__fini(chassis_interfaces__msg__ChassisStatus__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      chassis_interfaces__msg__ChassisStatus__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

chassis_interfaces__msg__ChassisStatus__Sequence *
chassis_interfaces__msg__ChassisStatus__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__ChassisStatus__Sequence * array = (chassis_interfaces__msg__ChassisStatus__Sequence *)allocator.allocate(sizeof(chassis_interfaces__msg__ChassisStatus__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = chassis_interfaces__msg__ChassisStatus__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
chassis_interfaces__msg__ChassisStatus__Sequence__destroy(chassis_interfaces__msg__ChassisStatus__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    chassis_interfaces__msg__ChassisStatus__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
chassis_interfaces__msg__ChassisStatus__Sequence__are_equal(const chassis_interfaces__msg__ChassisStatus__Sequence * lhs, const chassis_interfaces__msg__ChassisStatus__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!chassis_interfaces__msg__ChassisStatus__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
chassis_interfaces__msg__ChassisStatus__Sequence__copy(
  const chassis_interfaces__msg__ChassisStatus__Sequence * input,
  chassis_interfaces__msg__ChassisStatus__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(chassis_interfaces__msg__ChassisStatus)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(chassis_interfaces__msg__ChassisStatus);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    chassis_interfaces__msg__ChassisStatus * data =
      (chassis_interfaces__msg__ChassisStatus *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!chassis_interfaces__msg__ChassisStatus__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          chassis_interfaces__msg__ChassisStatus__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!chassis_interfaces__msg__ChassisStatus__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}

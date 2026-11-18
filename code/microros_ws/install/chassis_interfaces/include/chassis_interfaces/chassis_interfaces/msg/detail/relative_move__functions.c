// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from chassis_interfaces:msg/RelativeMove.idl
// generated code does not contain a copyright notice
#include "chassis_interfaces/msg/detail/relative_move__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


bool
chassis_interfaces__msg__RelativeMove__init(chassis_interfaces__msg__RelativeMove * msg)
{
  if (!msg) {
    return false;
  }
  // request_id
  // dx_m
  // dy_m
  // dyaw_rad
  // max_linear_speed_mps
  // max_angular_speed_rad_s
  // timeout_ms
  return true;
}

void
chassis_interfaces__msg__RelativeMove__fini(chassis_interfaces__msg__RelativeMove * msg)
{
  if (!msg) {
    return;
  }
  // request_id
  // dx_m
  // dy_m
  // dyaw_rad
  // max_linear_speed_mps
  // max_angular_speed_rad_s
  // timeout_ms
}

bool
chassis_interfaces__msg__RelativeMove__are_equal(const chassis_interfaces__msg__RelativeMove * lhs, const chassis_interfaces__msg__RelativeMove * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // request_id
  if (lhs->request_id != rhs->request_id) {
    return false;
  }
  // dx_m
  if (lhs->dx_m != rhs->dx_m) {
    return false;
  }
  // dy_m
  if (lhs->dy_m != rhs->dy_m) {
    return false;
  }
  // dyaw_rad
  if (lhs->dyaw_rad != rhs->dyaw_rad) {
    return false;
  }
  // max_linear_speed_mps
  if (lhs->max_linear_speed_mps != rhs->max_linear_speed_mps) {
    return false;
  }
  // max_angular_speed_rad_s
  if (lhs->max_angular_speed_rad_s != rhs->max_angular_speed_rad_s) {
    return false;
  }
  // timeout_ms
  if (lhs->timeout_ms != rhs->timeout_ms) {
    return false;
  }
  return true;
}

bool
chassis_interfaces__msg__RelativeMove__copy(
  const chassis_interfaces__msg__RelativeMove * input,
  chassis_interfaces__msg__RelativeMove * output)
{
  if (!input || !output) {
    return false;
  }
  // request_id
  output->request_id = input->request_id;
  // dx_m
  output->dx_m = input->dx_m;
  // dy_m
  output->dy_m = input->dy_m;
  // dyaw_rad
  output->dyaw_rad = input->dyaw_rad;
  // max_linear_speed_mps
  output->max_linear_speed_mps = input->max_linear_speed_mps;
  // max_angular_speed_rad_s
  output->max_angular_speed_rad_s = input->max_angular_speed_rad_s;
  // timeout_ms
  output->timeout_ms = input->timeout_ms;
  return true;
}

chassis_interfaces__msg__RelativeMove *
chassis_interfaces__msg__RelativeMove__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__RelativeMove * msg = (chassis_interfaces__msg__RelativeMove *)allocator.allocate(sizeof(chassis_interfaces__msg__RelativeMove), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(chassis_interfaces__msg__RelativeMove));
  bool success = chassis_interfaces__msg__RelativeMove__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
chassis_interfaces__msg__RelativeMove__destroy(chassis_interfaces__msg__RelativeMove * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    chassis_interfaces__msg__RelativeMove__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
chassis_interfaces__msg__RelativeMove__Sequence__init(chassis_interfaces__msg__RelativeMove__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__RelativeMove * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(chassis_interfaces__msg__RelativeMove)) {
      return false;
    }
    data = (chassis_interfaces__msg__RelativeMove *)allocator.zero_allocate(size, sizeof(chassis_interfaces__msg__RelativeMove), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = chassis_interfaces__msg__RelativeMove__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        chassis_interfaces__msg__RelativeMove__fini(&data[i - 1]);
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
chassis_interfaces__msg__RelativeMove__Sequence__fini(chassis_interfaces__msg__RelativeMove__Sequence * array)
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
      chassis_interfaces__msg__RelativeMove__fini(&array->data[i]);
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

chassis_interfaces__msg__RelativeMove__Sequence *
chassis_interfaces__msg__RelativeMove__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__RelativeMove__Sequence * array = (chassis_interfaces__msg__RelativeMove__Sequence *)allocator.allocate(sizeof(chassis_interfaces__msg__RelativeMove__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = chassis_interfaces__msg__RelativeMove__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
chassis_interfaces__msg__RelativeMove__Sequence__destroy(chassis_interfaces__msg__RelativeMove__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    chassis_interfaces__msg__RelativeMove__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
chassis_interfaces__msg__RelativeMove__Sequence__are_equal(const chassis_interfaces__msg__RelativeMove__Sequence * lhs, const chassis_interfaces__msg__RelativeMove__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!chassis_interfaces__msg__RelativeMove__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
chassis_interfaces__msg__RelativeMove__Sequence__copy(
  const chassis_interfaces__msg__RelativeMove__Sequence * input,
  chassis_interfaces__msg__RelativeMove__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(chassis_interfaces__msg__RelativeMove)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(chassis_interfaces__msg__RelativeMove);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    chassis_interfaces__msg__RelativeMove * data =
      (chassis_interfaces__msg__RelativeMove *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!chassis_interfaces__msg__RelativeMove__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          chassis_interfaces__msg__RelativeMove__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!chassis_interfaces__msg__RelativeMove__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}

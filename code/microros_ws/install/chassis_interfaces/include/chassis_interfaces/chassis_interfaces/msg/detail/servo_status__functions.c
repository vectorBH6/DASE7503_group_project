// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from chassis_interfaces:msg/ServoStatus.idl
// generated code does not contain a copyright notice
#include "chassis_interfaces/msg/detail/servo_status__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


bool
chassis_interfaces__msg__ServoStatus__init(chassis_interfaces__msg__ServoStatus * msg)
{
  if (!msg) {
    return false;
  }
  // request_id
  // servo_id
  // angle_deg
  // pulse_us
  // accepted
  // error_code
  return true;
}

void
chassis_interfaces__msg__ServoStatus__fini(chassis_interfaces__msg__ServoStatus * msg)
{
  if (!msg) {
    return;
  }
  // request_id
  // servo_id
  // angle_deg
  // pulse_us
  // accepted
  // error_code
}

bool
chassis_interfaces__msg__ServoStatus__are_equal(const chassis_interfaces__msg__ServoStatus * lhs, const chassis_interfaces__msg__ServoStatus * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // request_id
  if (lhs->request_id != rhs->request_id) {
    return false;
  }
  // servo_id
  if (lhs->servo_id != rhs->servo_id) {
    return false;
  }
  // angle_deg
  if (lhs->angle_deg != rhs->angle_deg) {
    return false;
  }
  // pulse_us
  if (lhs->pulse_us != rhs->pulse_us) {
    return false;
  }
  // accepted
  if (lhs->accepted != rhs->accepted) {
    return false;
  }
  // error_code
  if (lhs->error_code != rhs->error_code) {
    return false;
  }
  return true;
}

bool
chassis_interfaces__msg__ServoStatus__copy(
  const chassis_interfaces__msg__ServoStatus * input,
  chassis_interfaces__msg__ServoStatus * output)
{
  if (!input || !output) {
    return false;
  }
  // request_id
  output->request_id = input->request_id;
  // servo_id
  output->servo_id = input->servo_id;
  // angle_deg
  output->angle_deg = input->angle_deg;
  // pulse_us
  output->pulse_us = input->pulse_us;
  // accepted
  output->accepted = input->accepted;
  // error_code
  output->error_code = input->error_code;
  return true;
}

chassis_interfaces__msg__ServoStatus *
chassis_interfaces__msg__ServoStatus__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__ServoStatus * msg = (chassis_interfaces__msg__ServoStatus *)allocator.allocate(sizeof(chassis_interfaces__msg__ServoStatus), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(chassis_interfaces__msg__ServoStatus));
  bool success = chassis_interfaces__msg__ServoStatus__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
chassis_interfaces__msg__ServoStatus__destroy(chassis_interfaces__msg__ServoStatus * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    chassis_interfaces__msg__ServoStatus__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
chassis_interfaces__msg__ServoStatus__Sequence__init(chassis_interfaces__msg__ServoStatus__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__ServoStatus * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(chassis_interfaces__msg__ServoStatus)) {
      return false;
    }
    data = (chassis_interfaces__msg__ServoStatus *)allocator.zero_allocate(size, sizeof(chassis_interfaces__msg__ServoStatus), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = chassis_interfaces__msg__ServoStatus__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        chassis_interfaces__msg__ServoStatus__fini(&data[i - 1]);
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
chassis_interfaces__msg__ServoStatus__Sequence__fini(chassis_interfaces__msg__ServoStatus__Sequence * array)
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
      chassis_interfaces__msg__ServoStatus__fini(&array->data[i]);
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

chassis_interfaces__msg__ServoStatus__Sequence *
chassis_interfaces__msg__ServoStatus__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__ServoStatus__Sequence * array = (chassis_interfaces__msg__ServoStatus__Sequence *)allocator.allocate(sizeof(chassis_interfaces__msg__ServoStatus__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = chassis_interfaces__msg__ServoStatus__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
chassis_interfaces__msg__ServoStatus__Sequence__destroy(chassis_interfaces__msg__ServoStatus__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    chassis_interfaces__msg__ServoStatus__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
chassis_interfaces__msg__ServoStatus__Sequence__are_equal(const chassis_interfaces__msg__ServoStatus__Sequence * lhs, const chassis_interfaces__msg__ServoStatus__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!chassis_interfaces__msg__ServoStatus__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
chassis_interfaces__msg__ServoStatus__Sequence__copy(
  const chassis_interfaces__msg__ServoStatus__Sequence * input,
  chassis_interfaces__msg__ServoStatus__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(chassis_interfaces__msg__ServoStatus)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(chassis_interfaces__msg__ServoStatus);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    chassis_interfaces__msg__ServoStatus * data =
      (chassis_interfaces__msg__ServoStatus *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!chassis_interfaces__msg__ServoStatus__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          chassis_interfaces__msg__ServoStatus__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!chassis_interfaces__msg__ServoStatus__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}

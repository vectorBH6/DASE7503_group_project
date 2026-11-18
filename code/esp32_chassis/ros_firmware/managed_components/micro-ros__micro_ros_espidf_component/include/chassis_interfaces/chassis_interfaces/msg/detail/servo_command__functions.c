// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from chassis_interfaces:msg/ServoCommand.idl
// generated code does not contain a copyright notice
#include "chassis_interfaces/msg/detail/servo_command__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


bool
chassis_interfaces__msg__ServoCommand__init(chassis_interfaces__msg__ServoCommand * msg)
{
  if (!msg) {
    return false;
  }
  // request_id
  // servo_id
  // angle_deg
  // speed_deg_s
  return true;
}

void
chassis_interfaces__msg__ServoCommand__fini(chassis_interfaces__msg__ServoCommand * msg)
{
  if (!msg) {
    return;
  }
  // request_id
  // servo_id
  // angle_deg
  // speed_deg_s
}

bool
chassis_interfaces__msg__ServoCommand__are_equal(const chassis_interfaces__msg__ServoCommand * lhs, const chassis_interfaces__msg__ServoCommand * rhs)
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
  // speed_deg_s
  if (lhs->speed_deg_s != rhs->speed_deg_s) {
    return false;
  }
  return true;
}

bool
chassis_interfaces__msg__ServoCommand__copy(
  const chassis_interfaces__msg__ServoCommand * input,
  chassis_interfaces__msg__ServoCommand * output)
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
  // speed_deg_s
  output->speed_deg_s = input->speed_deg_s;
  return true;
}

chassis_interfaces__msg__ServoCommand *
chassis_interfaces__msg__ServoCommand__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__ServoCommand * msg = (chassis_interfaces__msg__ServoCommand *)allocator.allocate(sizeof(chassis_interfaces__msg__ServoCommand), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(chassis_interfaces__msg__ServoCommand));
  bool success = chassis_interfaces__msg__ServoCommand__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
chassis_interfaces__msg__ServoCommand__destroy(chassis_interfaces__msg__ServoCommand * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    chassis_interfaces__msg__ServoCommand__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
chassis_interfaces__msg__ServoCommand__Sequence__init(chassis_interfaces__msg__ServoCommand__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__ServoCommand * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(chassis_interfaces__msg__ServoCommand)) {
      return false;
    }
    data = (chassis_interfaces__msg__ServoCommand *)allocator.zero_allocate(size, sizeof(chassis_interfaces__msg__ServoCommand), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = chassis_interfaces__msg__ServoCommand__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        chassis_interfaces__msg__ServoCommand__fini(&data[i - 1]);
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
chassis_interfaces__msg__ServoCommand__Sequence__fini(chassis_interfaces__msg__ServoCommand__Sequence * array)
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
      chassis_interfaces__msg__ServoCommand__fini(&array->data[i]);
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

chassis_interfaces__msg__ServoCommand__Sequence *
chassis_interfaces__msg__ServoCommand__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  chassis_interfaces__msg__ServoCommand__Sequence * array = (chassis_interfaces__msg__ServoCommand__Sequence *)allocator.allocate(sizeof(chassis_interfaces__msg__ServoCommand__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = chassis_interfaces__msg__ServoCommand__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
chassis_interfaces__msg__ServoCommand__Sequence__destroy(chassis_interfaces__msg__ServoCommand__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    chassis_interfaces__msg__ServoCommand__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
chassis_interfaces__msg__ServoCommand__Sequence__are_equal(const chassis_interfaces__msg__ServoCommand__Sequence * lhs, const chassis_interfaces__msg__ServoCommand__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!chassis_interfaces__msg__ServoCommand__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
chassis_interfaces__msg__ServoCommand__Sequence__copy(
  const chassis_interfaces__msg__ServoCommand__Sequence * input,
  chassis_interfaces__msg__ServoCommand__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(chassis_interfaces__msg__ServoCommand)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(chassis_interfaces__msg__ServoCommand);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    chassis_interfaces__msg__ServoCommand * data =
      (chassis_interfaces__msg__ServoCommand *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!chassis_interfaces__msg__ServoCommand__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          chassis_interfaces__msg__ServoCommand__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!chassis_interfaces__msg__ServoCommand__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}

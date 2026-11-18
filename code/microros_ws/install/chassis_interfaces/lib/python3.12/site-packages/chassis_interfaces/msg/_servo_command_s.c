// generated from rosidl_generator_py/resource/_idl_support.c.em
// with input from chassis_interfaces:msg/ServoCommand.idl
// generated code does not contain a copyright notice
#define NPY_NO_DEPRECATED_API NPY_1_7_API_VERSION
#include <Python.h>
#include <stdbool.h>
#ifndef _WIN32
# pragma GCC diagnostic push
# pragma GCC diagnostic ignored "-Wunused-function"
#endif
#include "numpy/ndarrayobject.h"
#ifndef _WIN32
# pragma GCC diagnostic pop
#endif
#include "rosidl_runtime_c/visibility_control.h"
#include "chassis_interfaces/msg/detail/servo_command__struct.h"
#include "chassis_interfaces/msg/detail/servo_command__functions.h"


ROSIDL_GENERATOR_C_EXPORT
bool chassis_interfaces__msg__servo_command__convert_from_py(PyObject * _pymsg, void * _ros_message)
{
  // check that the passed message is of the expected Python class
  {
    char full_classname_dest[51];
    {
      char * class_name = NULL;
      char * module_name = NULL;
      {
        PyObject * class_attr = PyObject_GetAttrString(_pymsg, "__class__");
        if (class_attr) {
          PyObject * name_attr = PyObject_GetAttrString(class_attr, "__name__");
          if (name_attr) {
            class_name = (char *)PyUnicode_1BYTE_DATA(name_attr);
            Py_DECREF(name_attr);
          }
          PyObject * module_attr = PyObject_GetAttrString(class_attr, "__module__");
          if (module_attr) {
            module_name = (char *)PyUnicode_1BYTE_DATA(module_attr);
            Py_DECREF(module_attr);
          }
          Py_DECREF(class_attr);
        }
      }
      if (!class_name || !module_name) {
        return false;
      }
      snprintf(full_classname_dest, sizeof(full_classname_dest), "%s.%s", module_name, class_name);
    }
    assert(strncmp("chassis_interfaces.msg._servo_command.ServoCommand", full_classname_dest, 50) == 0);
  }
  chassis_interfaces__msg__ServoCommand * ros_message = _ros_message;
  {  // request_id
    PyObject * field = PyObject_GetAttrString(_pymsg, "request_id");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->request_id = PyLong_AsUnsignedLong(field);
    Py_DECREF(field);
  }
  {  // servo_id
    PyObject * field = PyObject_GetAttrString(_pymsg, "servo_id");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->servo_id = (uint8_t)PyLong_AsUnsignedLong(field);
    Py_DECREF(field);
  }
  {  // angle_deg
    PyObject * field = PyObject_GetAttrString(_pymsg, "angle_deg");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->angle_deg = (uint16_t)PyLong_AsUnsignedLong(field);
    Py_DECREF(field);
  }
  {  // speed_deg_s
    PyObject * field = PyObject_GetAttrString(_pymsg, "speed_deg_s");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->speed_deg_s = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }

  return true;
}

ROSIDL_GENERATOR_C_EXPORT
PyObject * chassis_interfaces__msg__servo_command__convert_to_py(void * raw_ros_message)
{
  /* NOTE(esteve): Call constructor of ServoCommand */
  PyObject * _pymessage = NULL;
  {
    PyObject * pymessage_module = PyImport_ImportModule("chassis_interfaces.msg._servo_command");
    assert(pymessage_module);
    PyObject * pymessage_class = PyObject_GetAttrString(pymessage_module, "ServoCommand");
    assert(pymessage_class);
    Py_DECREF(pymessage_module);
    _pymessage = PyObject_CallObject(pymessage_class, NULL);
    Py_DECREF(pymessage_class);
    if (!_pymessage) {
      return NULL;
    }
  }
  chassis_interfaces__msg__ServoCommand * ros_message = (chassis_interfaces__msg__ServoCommand *)raw_ros_message;
  {  // request_id
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLong(ros_message->request_id);
    {
      int rc = PyObject_SetAttrString(_pymessage, "request_id", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // servo_id
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLong(ros_message->servo_id);
    {
      int rc = PyObject_SetAttrString(_pymessage, "servo_id", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // angle_deg
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLong(ros_message->angle_deg);
    {
      int rc = PyObject_SetAttrString(_pymessage, "angle_deg", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // speed_deg_s
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->speed_deg_s);
    {
      int rc = PyObject_SetAttrString(_pymessage, "speed_deg_s", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }

  // ownership of _pymessage is transferred to the caller
  return _pymessage;
}

// generated from rosidl_generator_py/resource/_idl_support.c.em
// with input from chassis_interfaces:msg/RelativeMove.idl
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
#include "chassis_interfaces/msg/detail/relative_move__struct.h"
#include "chassis_interfaces/msg/detail/relative_move__functions.h"


ROSIDL_GENERATOR_C_EXPORT
bool chassis_interfaces__msg__relative_move__convert_from_py(PyObject * _pymsg, void * _ros_message)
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
    assert(strncmp("chassis_interfaces.msg._relative_move.RelativeMove", full_classname_dest, 50) == 0);
  }
  chassis_interfaces__msg__RelativeMove * ros_message = _ros_message;
  {  // request_id
    PyObject * field = PyObject_GetAttrString(_pymsg, "request_id");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->request_id = PyLong_AsUnsignedLong(field);
    Py_DECREF(field);
  }
  {  // dx_m
    PyObject * field = PyObject_GetAttrString(_pymsg, "dx_m");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->dx_m = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // dy_m
    PyObject * field = PyObject_GetAttrString(_pymsg, "dy_m");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->dy_m = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // dyaw_rad
    PyObject * field = PyObject_GetAttrString(_pymsg, "dyaw_rad");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->dyaw_rad = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // max_linear_speed_mps
    PyObject * field = PyObject_GetAttrString(_pymsg, "max_linear_speed_mps");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->max_linear_speed_mps = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // max_angular_speed_rad_s
    PyObject * field = PyObject_GetAttrString(_pymsg, "max_angular_speed_rad_s");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->max_angular_speed_rad_s = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // timeout_ms
    PyObject * field = PyObject_GetAttrString(_pymsg, "timeout_ms");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->timeout_ms = PyLong_AsUnsignedLong(field);
    Py_DECREF(field);
  }

  return true;
}

ROSIDL_GENERATOR_C_EXPORT
PyObject * chassis_interfaces__msg__relative_move__convert_to_py(void * raw_ros_message)
{
  /* NOTE(esteve): Call constructor of RelativeMove */
  PyObject * _pymessage = NULL;
  {
    PyObject * pymessage_module = PyImport_ImportModule("chassis_interfaces.msg._relative_move");
    assert(pymessage_module);
    PyObject * pymessage_class = PyObject_GetAttrString(pymessage_module, "RelativeMove");
    assert(pymessage_class);
    Py_DECREF(pymessage_module);
    _pymessage = PyObject_CallObject(pymessage_class, NULL);
    Py_DECREF(pymessage_class);
    if (!_pymessage) {
      return NULL;
    }
  }
  chassis_interfaces__msg__RelativeMove * ros_message = (chassis_interfaces__msg__RelativeMove *)raw_ros_message;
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
  {  // dx_m
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->dx_m);
    {
      int rc = PyObject_SetAttrString(_pymessage, "dx_m", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // dy_m
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->dy_m);
    {
      int rc = PyObject_SetAttrString(_pymessage, "dy_m", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // dyaw_rad
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->dyaw_rad);
    {
      int rc = PyObject_SetAttrString(_pymessage, "dyaw_rad", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // max_linear_speed_mps
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->max_linear_speed_mps);
    {
      int rc = PyObject_SetAttrString(_pymessage, "max_linear_speed_mps", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // max_angular_speed_rad_s
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->max_angular_speed_rad_s);
    {
      int rc = PyObject_SetAttrString(_pymessage, "max_angular_speed_rad_s", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // timeout_ms
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLong(ros_message->timeout_ms);
    {
      int rc = PyObject_SetAttrString(_pymessage, "timeout_ms", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }

  // ownership of _pymessage is transferred to the caller
  return _pymessage;
}

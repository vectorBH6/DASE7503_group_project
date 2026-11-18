// generated from rosidl_generator_py/resource/_idl_support.c.em
// with input from chassis_interfaces:msg/ChassisStatus.idl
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
#include "chassis_interfaces/msg/detail/chassis_status__struct.h"
#include "chassis_interfaces/msg/detail/chassis_status__functions.h"

#include "rosidl_runtime_c/primitives_sequence.h"
#include "rosidl_runtime_c/primitives_sequence_functions.h"


ROSIDL_GENERATOR_C_EXPORT
bool chassis_interfaces__msg__chassis_status__convert_from_py(PyObject * _pymsg, void * _ros_message)
{
  // check that the passed message is of the expected Python class
  {
    char full_classname_dest[53];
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
    assert(strncmp("chassis_interfaces.msg._chassis_status.ChassisStatus", full_classname_dest, 52) == 0);
  }
  chassis_interfaces__msg__ChassisStatus * ros_message = _ros_message;
  {  // last_command_id
    PyObject * field = PyObject_GetAttrString(_pymsg, "last_command_id");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->last_command_id = PyLong_AsUnsignedLong(field);
    Py_DECREF(field);
  }
  {  // last_command_result
    PyObject * field = PyObject_GetAttrString(_pymsg, "last_command_result");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->last_command_result = (uint8_t)PyLong_AsUnsignedLong(field);
    Py_DECREF(field);
  }
  {  // last_command_error
    PyObject * field = PyObject_GetAttrString(_pymsg, "last_command_error");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->last_command_error = (int32_t)PyLong_AsLong(field);
    Py_DECREF(field);
  }
  {  // action_id
    PyObject * field = PyObject_GetAttrString(_pymsg, "action_id");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->action_id = PyLong_AsUnsignedLong(field);
    Py_DECREF(field);
  }
  {  // action_state
    PyObject * field = PyObject_GetAttrString(_pymsg, "action_state");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->action_state = (uint8_t)PyLong_AsUnsignedLong(field);
    Py_DECREF(field);
  }
  {  // fault
    PyObject * field = PyObject_GetAttrString(_pymsg, "fault");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->fault = (uint8_t)PyLong_AsUnsignedLong(field);
    Py_DECREF(field);
  }
  {  // emergency_stopped
    PyObject * field = PyObject_GetAttrString(_pymsg, "emergency_stopped");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->emergency_stopped = (Py_True == field);
    Py_DECREF(field);
  }
  {  // remaining_x_m
    PyObject * field = PyObject_GetAttrString(_pymsg, "remaining_x_m");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->remaining_x_m = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // remaining_y_m
    PyObject * field = PyObject_GetAttrString(_pymsg, "remaining_y_m");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->remaining_y_m = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // remaining_yaw_rad
    PyObject * field = PyObject_GetAttrString(_pymsg, "remaining_yaw_rad");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->remaining_yaw_rad = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // x_m
    PyObject * field = PyObject_GetAttrString(_pymsg, "x_m");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->x_m = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // y_m
    PyObject * field = PyObject_GetAttrString(_pymsg, "y_m");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->y_m = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // yaw_rad
    PyObject * field = PyObject_GetAttrString(_pymsg, "yaw_rad");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->yaw_rad = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // vx_mps
    PyObject * field = PyObject_GetAttrString(_pymsg, "vx_mps");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->vx_mps = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // vy_mps
    PyObject * field = PyObject_GetAttrString(_pymsg, "vy_mps");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->vy_mps = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // wz_rad_s
    PyObject * field = PyObject_GetAttrString(_pymsg, "wz_rad_s");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->wz_rad_s = (float)PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // wheel_target_mps
    PyObject * field = PyObject_GetAttrString(_pymsg, "wheel_target_mps");
    if (!field) {
      return false;
    }
    {
      // TODO(dirk-thomas) use a better way to check the type before casting
      assert(field->ob_type != NULL);
      assert(field->ob_type->tp_name != NULL);
      assert(strcmp(field->ob_type->tp_name, "numpy.ndarray") == 0);
      PyArrayObject * seq_field = (PyArrayObject *)field;
      Py_INCREF(seq_field);
      assert(PyArray_NDIM(seq_field) == 1);
      assert(PyArray_TYPE(seq_field) == NPY_FLOAT32);
      Py_ssize_t size = 4;
      float * dest = ros_message->wheel_target_mps;
      for (Py_ssize_t i = 0; i < size; ++i) {
        float tmp = *(npy_float32 *)PyArray_GETPTR1(seq_field, i);
        memcpy(&dest[i], &tmp, sizeof(float));
      }
      Py_DECREF(seq_field);
    }
    Py_DECREF(field);
  }
  {  // wheel_measured_mps
    PyObject * field = PyObject_GetAttrString(_pymsg, "wheel_measured_mps");
    if (!field) {
      return false;
    }
    {
      // TODO(dirk-thomas) use a better way to check the type before casting
      assert(field->ob_type != NULL);
      assert(field->ob_type->tp_name != NULL);
      assert(strcmp(field->ob_type->tp_name, "numpy.ndarray") == 0);
      PyArrayObject * seq_field = (PyArrayObject *)field;
      Py_INCREF(seq_field);
      assert(PyArray_NDIM(seq_field) == 1);
      assert(PyArray_TYPE(seq_field) == NPY_FLOAT32);
      Py_ssize_t size = 4;
      float * dest = ros_message->wheel_measured_mps;
      for (Py_ssize_t i = 0; i < size; ++i) {
        float tmp = *(npy_float32 *)PyArray_GETPTR1(seq_field, i);
        memcpy(&dest[i], &tmp, sizeof(float));
      }
      Py_DECREF(seq_field);
    }
    Py_DECREF(field);
  }
  {  // wheel_duty
    PyObject * field = PyObject_GetAttrString(_pymsg, "wheel_duty");
    if (!field) {
      return false;
    }
    {
      // TODO(dirk-thomas) use a better way to check the type before casting
      assert(field->ob_type != NULL);
      assert(field->ob_type->tp_name != NULL);
      assert(strcmp(field->ob_type->tp_name, "numpy.ndarray") == 0);
      PyArrayObject * seq_field = (PyArrayObject *)field;
      Py_INCREF(seq_field);
      assert(PyArray_NDIM(seq_field) == 1);
      assert(PyArray_TYPE(seq_field) == NPY_FLOAT32);
      Py_ssize_t size = 4;
      float * dest = ros_message->wheel_duty;
      for (Py_ssize_t i = 0; i < size; ++i) {
        float tmp = *(npy_float32 *)PyArray_GETPTR1(seq_field, i);
        memcpy(&dest[i], &tmp, sizeof(float));
      }
      Py_DECREF(seq_field);
    }
    Py_DECREF(field);
  }
  {  // wheel_encoder_count
    PyObject * field = PyObject_GetAttrString(_pymsg, "wheel_encoder_count");
    if (!field) {
      return false;
    }
    {
      // TODO(dirk-thomas) use a better way to check the type before casting
      assert(field->ob_type != NULL);
      assert(field->ob_type->tp_name != NULL);
      assert(strcmp(field->ob_type->tp_name, "numpy.ndarray") == 0);
      PyArrayObject * seq_field = (PyArrayObject *)field;
      Py_INCREF(seq_field);
      assert(PyArray_NDIM(seq_field) == 1);
      assert(PyArray_TYPE(seq_field) == NPY_INT32);
      Py_ssize_t size = 4;
      int32_t * dest = ros_message->wheel_encoder_count;
      for (Py_ssize_t i = 0; i < size; ++i) {
        int32_t tmp = *(npy_int32 *)PyArray_GETPTR1(seq_field, i);
        memcpy(&dest[i], &tmp, sizeof(int32_t));
      }
      Py_DECREF(seq_field);
    }
    Py_DECREF(field);
  }

  return true;
}

ROSIDL_GENERATOR_C_EXPORT
PyObject * chassis_interfaces__msg__chassis_status__convert_to_py(void * raw_ros_message)
{
  /* NOTE(esteve): Call constructor of ChassisStatus */
  PyObject * _pymessage = NULL;
  {
    PyObject * pymessage_module = PyImport_ImportModule("chassis_interfaces.msg._chassis_status");
    assert(pymessage_module);
    PyObject * pymessage_class = PyObject_GetAttrString(pymessage_module, "ChassisStatus");
    assert(pymessage_class);
    Py_DECREF(pymessage_module);
    _pymessage = PyObject_CallObject(pymessage_class, NULL);
    Py_DECREF(pymessage_class);
    if (!_pymessage) {
      return NULL;
    }
  }
  chassis_interfaces__msg__ChassisStatus * ros_message = (chassis_interfaces__msg__ChassisStatus *)raw_ros_message;
  {  // last_command_id
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLong(ros_message->last_command_id);
    {
      int rc = PyObject_SetAttrString(_pymessage, "last_command_id", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // last_command_result
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLong(ros_message->last_command_result);
    {
      int rc = PyObject_SetAttrString(_pymessage, "last_command_result", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // last_command_error
    PyObject * field = NULL;
    field = PyLong_FromLong(ros_message->last_command_error);
    {
      int rc = PyObject_SetAttrString(_pymessage, "last_command_error", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // action_id
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLong(ros_message->action_id);
    {
      int rc = PyObject_SetAttrString(_pymessage, "action_id", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // action_state
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLong(ros_message->action_state);
    {
      int rc = PyObject_SetAttrString(_pymessage, "action_state", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // fault
    PyObject * field = NULL;
    field = PyLong_FromUnsignedLong(ros_message->fault);
    {
      int rc = PyObject_SetAttrString(_pymessage, "fault", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // emergency_stopped
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->emergency_stopped ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "emergency_stopped", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // remaining_x_m
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->remaining_x_m);
    {
      int rc = PyObject_SetAttrString(_pymessage, "remaining_x_m", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // remaining_y_m
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->remaining_y_m);
    {
      int rc = PyObject_SetAttrString(_pymessage, "remaining_y_m", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // remaining_yaw_rad
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->remaining_yaw_rad);
    {
      int rc = PyObject_SetAttrString(_pymessage, "remaining_yaw_rad", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // x_m
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->x_m);
    {
      int rc = PyObject_SetAttrString(_pymessage, "x_m", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // y_m
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->y_m);
    {
      int rc = PyObject_SetAttrString(_pymessage, "y_m", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // yaw_rad
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->yaw_rad);
    {
      int rc = PyObject_SetAttrString(_pymessage, "yaw_rad", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // vx_mps
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->vx_mps);
    {
      int rc = PyObject_SetAttrString(_pymessage, "vx_mps", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // vy_mps
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->vy_mps);
    {
      int rc = PyObject_SetAttrString(_pymessage, "vy_mps", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // wz_rad_s
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->wz_rad_s);
    {
      int rc = PyObject_SetAttrString(_pymessage, "wz_rad_s", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // wheel_target_mps
    PyObject * field = NULL;
    field = PyObject_GetAttrString(_pymessage, "wheel_target_mps");
    if (!field) {
      return NULL;
    }
    assert(field->ob_type != NULL);
    assert(field->ob_type->tp_name != NULL);
    assert(strcmp(field->ob_type->tp_name, "numpy.ndarray") == 0);
    PyArrayObject * seq_field = (PyArrayObject *)field;
    assert(PyArray_NDIM(seq_field) == 1);
    assert(PyArray_TYPE(seq_field) == NPY_FLOAT32);
    assert(sizeof(npy_float32) == sizeof(float));
    npy_float32 * dst = (npy_float32 *)PyArray_GETPTR1(seq_field, 0);
    float * src = &(ros_message->wheel_target_mps[0]);
    memcpy(dst, src, 4 * sizeof(float));
    Py_DECREF(field);
  }
  {  // wheel_measured_mps
    PyObject * field = NULL;
    field = PyObject_GetAttrString(_pymessage, "wheel_measured_mps");
    if (!field) {
      return NULL;
    }
    assert(field->ob_type != NULL);
    assert(field->ob_type->tp_name != NULL);
    assert(strcmp(field->ob_type->tp_name, "numpy.ndarray") == 0);
    PyArrayObject * seq_field = (PyArrayObject *)field;
    assert(PyArray_NDIM(seq_field) == 1);
    assert(PyArray_TYPE(seq_field) == NPY_FLOAT32);
    assert(sizeof(npy_float32) == sizeof(float));
    npy_float32 * dst = (npy_float32 *)PyArray_GETPTR1(seq_field, 0);
    float * src = &(ros_message->wheel_measured_mps[0]);
    memcpy(dst, src, 4 * sizeof(float));
    Py_DECREF(field);
  }
  {  // wheel_duty
    PyObject * field = NULL;
    field = PyObject_GetAttrString(_pymessage, "wheel_duty");
    if (!field) {
      return NULL;
    }
    assert(field->ob_type != NULL);
    assert(field->ob_type->tp_name != NULL);
    assert(strcmp(field->ob_type->tp_name, "numpy.ndarray") == 0);
    PyArrayObject * seq_field = (PyArrayObject *)field;
    assert(PyArray_NDIM(seq_field) == 1);
    assert(PyArray_TYPE(seq_field) == NPY_FLOAT32);
    assert(sizeof(npy_float32) == sizeof(float));
    npy_float32 * dst = (npy_float32 *)PyArray_GETPTR1(seq_field, 0);
    float * src = &(ros_message->wheel_duty[0]);
    memcpy(dst, src, 4 * sizeof(float));
    Py_DECREF(field);
  }
  {  // wheel_encoder_count
    PyObject * field = NULL;
    field = PyObject_GetAttrString(_pymessage, "wheel_encoder_count");
    if (!field) {
      return NULL;
    }
    assert(field->ob_type != NULL);
    assert(field->ob_type->tp_name != NULL);
    assert(strcmp(field->ob_type->tp_name, "numpy.ndarray") == 0);
    PyArrayObject * seq_field = (PyArrayObject *)field;
    assert(PyArray_NDIM(seq_field) == 1);
    assert(PyArray_TYPE(seq_field) == NPY_INT32);
    assert(sizeof(npy_int32) == sizeof(int32_t));
    npy_int32 * dst = (npy_int32 *)PyArray_GETPTR1(seq_field, 0);
    int32_t * src = &(ros_message->wheel_encoder_count[0]);
    memcpy(dst, src, 4 * sizeof(int32_t));
    Py_DECREF(field);
  }

  // ownership of _pymessage is transferred to the caller
  return _pymessage;
}

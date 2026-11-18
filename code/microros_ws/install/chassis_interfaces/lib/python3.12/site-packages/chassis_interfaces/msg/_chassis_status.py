# generated from rosidl_generator_py/resource/_idl.py.em
# with input from chassis_interfaces:msg/ChassisStatus.idl
# generated code does not contain a copyright notice

# This is being done at the module level and not on the instance level to avoid looking
# for the same variable multiple times on each instance. This variable is not supposed to
# change during runtime so it makes sense to only look for it once.
from os import getenv

ros_python_check_fields = getenv('ROS_PYTHON_CHECK_FIELDS', default='')


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

# Member 'wheel_target_mps'
# Member 'wheel_measured_mps'
# Member 'wheel_duty'
# Member 'wheel_encoder_count'
import numpy  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_ChassisStatus(type):
    """Metaclass of message 'ChassisStatus'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
        'COMMAND_NONE': 0,
        'COMMAND_ACCEPTED': 1,
        'COMMAND_REJECTED': 2,
        'ACTION_IDLE': 0,
        'ACTION_RUNNING': 1,
        'ACTION_SUCCEEDED': 2,
        'ACTION_CANCELLED': 3,
        'ACTION_TIMED_OUT': 4,
        'ACTION_FAULT': 5,
        'FAULT_NONE': 0,
        'FAULT_ENCODER_READ': 1,
        'FAULT_MOTOR_OUTPUT': 2,
    }

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('chassis_interfaces')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'chassis_interfaces.msg.ChassisStatus')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__chassis_status
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__chassis_status
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__chassis_status
            cls._TYPE_SUPPORT = module.type_support_msg__msg__chassis_status
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__chassis_status

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
            'COMMAND_NONE': cls.__constants['COMMAND_NONE'],
            'COMMAND_ACCEPTED': cls.__constants['COMMAND_ACCEPTED'],
            'COMMAND_REJECTED': cls.__constants['COMMAND_REJECTED'],
            'ACTION_IDLE': cls.__constants['ACTION_IDLE'],
            'ACTION_RUNNING': cls.__constants['ACTION_RUNNING'],
            'ACTION_SUCCEEDED': cls.__constants['ACTION_SUCCEEDED'],
            'ACTION_CANCELLED': cls.__constants['ACTION_CANCELLED'],
            'ACTION_TIMED_OUT': cls.__constants['ACTION_TIMED_OUT'],
            'ACTION_FAULT': cls.__constants['ACTION_FAULT'],
            'FAULT_NONE': cls.__constants['FAULT_NONE'],
            'FAULT_ENCODER_READ': cls.__constants['FAULT_ENCODER_READ'],
            'FAULT_MOTOR_OUTPUT': cls.__constants['FAULT_MOTOR_OUTPUT'],
        }

    @property
    def COMMAND_NONE(self):
        """Message constant 'COMMAND_NONE'."""
        return Metaclass_ChassisStatus.__constants['COMMAND_NONE']

    @property
    def COMMAND_ACCEPTED(self):
        """Message constant 'COMMAND_ACCEPTED'."""
        return Metaclass_ChassisStatus.__constants['COMMAND_ACCEPTED']

    @property
    def COMMAND_REJECTED(self):
        """Message constant 'COMMAND_REJECTED'."""
        return Metaclass_ChassisStatus.__constants['COMMAND_REJECTED']

    @property
    def ACTION_IDLE(self):
        """Message constant 'ACTION_IDLE'."""
        return Metaclass_ChassisStatus.__constants['ACTION_IDLE']

    @property
    def ACTION_RUNNING(self):
        """Message constant 'ACTION_RUNNING'."""
        return Metaclass_ChassisStatus.__constants['ACTION_RUNNING']

    @property
    def ACTION_SUCCEEDED(self):
        """Message constant 'ACTION_SUCCEEDED'."""
        return Metaclass_ChassisStatus.__constants['ACTION_SUCCEEDED']

    @property
    def ACTION_CANCELLED(self):
        """Message constant 'ACTION_CANCELLED'."""
        return Metaclass_ChassisStatus.__constants['ACTION_CANCELLED']

    @property
    def ACTION_TIMED_OUT(self):
        """Message constant 'ACTION_TIMED_OUT'."""
        return Metaclass_ChassisStatus.__constants['ACTION_TIMED_OUT']

    @property
    def ACTION_FAULT(self):
        """Message constant 'ACTION_FAULT'."""
        return Metaclass_ChassisStatus.__constants['ACTION_FAULT']

    @property
    def FAULT_NONE(self):
        """Message constant 'FAULT_NONE'."""
        return Metaclass_ChassisStatus.__constants['FAULT_NONE']

    @property
    def FAULT_ENCODER_READ(self):
        """Message constant 'FAULT_ENCODER_READ'."""
        return Metaclass_ChassisStatus.__constants['FAULT_ENCODER_READ']

    @property
    def FAULT_MOTOR_OUTPUT(self):
        """Message constant 'FAULT_MOTOR_OUTPUT'."""
        return Metaclass_ChassisStatus.__constants['FAULT_MOTOR_OUTPUT']


class ChassisStatus(metaclass=Metaclass_ChassisStatus):
    """
    Message class 'ChassisStatus'.

    Constants:
      COMMAND_NONE
      COMMAND_ACCEPTED
      COMMAND_REJECTED
      ACTION_IDLE
      ACTION_RUNNING
      ACTION_SUCCEEDED
      ACTION_CANCELLED
      ACTION_TIMED_OUT
      ACTION_FAULT
      FAULT_NONE
      FAULT_ENCODER_READ
      FAULT_MOTOR_OUTPUT
    """

    __slots__ = [
        '_last_command_id',
        '_last_command_result',
        '_last_command_error',
        '_action_id',
        '_action_state',
        '_fault',
        '_emergency_stopped',
        '_remaining_x_m',
        '_remaining_y_m',
        '_remaining_yaw_rad',
        '_x_m',
        '_y_m',
        '_yaw_rad',
        '_vx_mps',
        '_vy_mps',
        '_wz_rad_s',
        '_wheel_target_mps',
        '_wheel_measured_mps',
        '_wheel_duty',
        '_wheel_encoder_count',
        '_check_fields',
    ]

    _fields_and_field_types = {
        'last_command_id': 'uint32',
        'last_command_result': 'uint8',
        'last_command_error': 'int32',
        'action_id': 'uint32',
        'action_state': 'uint8',
        'fault': 'uint8',
        'emergency_stopped': 'boolean',
        'remaining_x_m': 'float',
        'remaining_y_m': 'float',
        'remaining_yaw_rad': 'float',
        'x_m': 'double',
        'y_m': 'double',
        'yaw_rad': 'double',
        'vx_mps': 'float',
        'vy_mps': 'float',
        'wz_rad_s': 'float',
        'wheel_target_mps': 'float[4]',
        'wheel_measured_mps': 'float[4]',
        'wheel_duty': 'float[4]',
        'wheel_encoder_count': 'int32[4]',
    }

    # This attribute is used to store an rosidl_parser.definition variable
    # related to the data type of each of the components the message.
    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('uint32'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.BasicType('int32'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint32'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.Array(rosidl_parser.definition.BasicType('float'), 4),  # noqa: E501
        rosidl_parser.definition.Array(rosidl_parser.definition.BasicType('float'), 4),  # noqa: E501
        rosidl_parser.definition.Array(rosidl_parser.definition.BasicType('float'), 4),  # noqa: E501
        rosidl_parser.definition.Array(rosidl_parser.definition.BasicType('int32'), 4),  # noqa: E501
    )

    def __init__(self, **kwargs):
        if 'check_fields' in kwargs:
            self._check_fields = kwargs['check_fields']
        else:
            self._check_fields = ros_python_check_fields == '1'
        if self._check_fields:
            assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
                'Invalid arguments passed to constructor: %s' % \
                ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.last_command_id = kwargs.get('last_command_id', int())
        self.last_command_result = kwargs.get('last_command_result', int())
        self.last_command_error = kwargs.get('last_command_error', int())
        self.action_id = kwargs.get('action_id', int())
        self.action_state = kwargs.get('action_state', int())
        self.fault = kwargs.get('fault', int())
        self.emergency_stopped = kwargs.get('emergency_stopped', bool())
        self.remaining_x_m = kwargs.get('remaining_x_m', float())
        self.remaining_y_m = kwargs.get('remaining_y_m', float())
        self.remaining_yaw_rad = kwargs.get('remaining_yaw_rad', float())
        self.x_m = kwargs.get('x_m', float())
        self.y_m = kwargs.get('y_m', float())
        self.yaw_rad = kwargs.get('yaw_rad', float())
        self.vx_mps = kwargs.get('vx_mps', float())
        self.vy_mps = kwargs.get('vy_mps', float())
        self.wz_rad_s = kwargs.get('wz_rad_s', float())
        if 'wheel_target_mps' not in kwargs:
            self.wheel_target_mps = numpy.zeros(4, dtype=numpy.float32)
        else:
            self.wheel_target_mps = kwargs.get('wheel_target_mps')
        if 'wheel_measured_mps' not in kwargs:
            self.wheel_measured_mps = numpy.zeros(4, dtype=numpy.float32)
        else:
            self.wheel_measured_mps = kwargs.get('wheel_measured_mps')
        if 'wheel_duty' not in kwargs:
            self.wheel_duty = numpy.zeros(4, dtype=numpy.float32)
        else:
            self.wheel_duty = kwargs.get('wheel_duty')
        if 'wheel_encoder_count' not in kwargs:
            self.wheel_encoder_count = numpy.zeros(4, dtype=numpy.int32)
        else:
            self.wheel_encoder_count = kwargs.get('wheel_encoder_count')

    def __repr__(self):
        typename = self.__class__.__module__.split('.')
        typename.pop()
        typename.append(self.__class__.__name__)
        args = []
        for s, t in zip(self.get_fields_and_field_types().keys(), self.SLOT_TYPES):
            field = getattr(self, s)
            fieldstr = repr(field)
            # We use Python array type for fields that can be directly stored
            # in them, and "normal" sequences for everything else.  If it is
            # a type that we store in an array, strip off the 'array' portion.
            if (
                isinstance(t, rosidl_parser.definition.AbstractSequence) and
                isinstance(t.value_type, rosidl_parser.definition.BasicType) and
                t.value_type.typename in ['float', 'double', 'int8', 'uint8', 'int16', 'uint16', 'int32', 'uint32', 'int64', 'uint64']
            ):
                if len(field) == 0:
                    fieldstr = '[]'
                else:
                    if self._check_fields:
                        assert fieldstr.startswith('array(')
                    prefix = "array('X', "
                    suffix = ')'
                    fieldstr = fieldstr[len(prefix):-len(suffix)]
            args.append(s + '=' + fieldstr)
        return '%s(%s)' % ('.'.join(typename), ', '.join(args))

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        if self.last_command_id != other.last_command_id:
            return False
        if self.last_command_result != other.last_command_result:
            return False
        if self.last_command_error != other.last_command_error:
            return False
        if self.action_id != other.action_id:
            return False
        if self.action_state != other.action_state:
            return False
        if self.fault != other.fault:
            return False
        if self.emergency_stopped != other.emergency_stopped:
            return False
        if self.remaining_x_m != other.remaining_x_m:
            return False
        if self.remaining_y_m != other.remaining_y_m:
            return False
        if self.remaining_yaw_rad != other.remaining_yaw_rad:
            return False
        if self.x_m != other.x_m:
            return False
        if self.y_m != other.y_m:
            return False
        if self.yaw_rad != other.yaw_rad:
            return False
        if self.vx_mps != other.vx_mps:
            return False
        if self.vy_mps != other.vy_mps:
            return False
        if self.wz_rad_s != other.wz_rad_s:
            return False
        if any(self.wheel_target_mps != other.wheel_target_mps):
            return False
        if any(self.wheel_measured_mps != other.wheel_measured_mps):
            return False
        if any(self.wheel_duty != other.wheel_duty):
            return False
        if any(self.wheel_encoder_count != other.wheel_encoder_count):
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def last_command_id(self):
        """Message field 'last_command_id'."""
        return self._last_command_id

    @last_command_id.setter
    def last_command_id(self, value):
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'last_command_id' field must be of type 'int'"
            assert value >= 0 and value < 4294967296, \
                "The 'last_command_id' field must be an unsigned integer in [0, 4294967295]"
        self._last_command_id = value

    @builtins.property
    def last_command_result(self):
        """Message field 'last_command_result'."""
        return self._last_command_result

    @last_command_result.setter
    def last_command_result(self, value):
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'last_command_result' field must be of type 'int'"
            assert value >= 0 and value < 256, \
                "The 'last_command_result' field must be an unsigned integer in [0, 255]"
        self._last_command_result = value

    @builtins.property
    def last_command_error(self):
        """Message field 'last_command_error'."""
        return self._last_command_error

    @last_command_error.setter
    def last_command_error(self, value):
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'last_command_error' field must be of type 'int'"
            assert value >= -2147483648 and value < 2147483648, \
                "The 'last_command_error' field must be an integer in [-2147483648, 2147483647]"
        self._last_command_error = value

    @builtins.property
    def action_id(self):
        """Message field 'action_id'."""
        return self._action_id

    @action_id.setter
    def action_id(self, value):
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'action_id' field must be of type 'int'"
            assert value >= 0 and value < 4294967296, \
                "The 'action_id' field must be an unsigned integer in [0, 4294967295]"
        self._action_id = value

    @builtins.property
    def action_state(self):
        """Message field 'action_state'."""
        return self._action_state

    @action_state.setter
    def action_state(self, value):
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'action_state' field must be of type 'int'"
            assert value >= 0 and value < 256, \
                "The 'action_state' field must be an unsigned integer in [0, 255]"
        self._action_state = value

    @builtins.property
    def fault(self):
        """Message field 'fault'."""
        return self._fault

    @fault.setter
    def fault(self, value):
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'fault' field must be of type 'int'"
            assert value >= 0 and value < 256, \
                "The 'fault' field must be an unsigned integer in [0, 255]"
        self._fault = value

    @builtins.property
    def emergency_stopped(self):
        """Message field 'emergency_stopped'."""
        return self._emergency_stopped

    @emergency_stopped.setter
    def emergency_stopped(self, value):
        if self._check_fields:
            assert \
                isinstance(value, bool), \
                "The 'emergency_stopped' field must be of type 'bool'"
        self._emergency_stopped = value

    @builtins.property
    def remaining_x_m(self):
        """Message field 'remaining_x_m'."""
        return self._remaining_x_m

    @remaining_x_m.setter
    def remaining_x_m(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'remaining_x_m' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'remaining_x_m' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._remaining_x_m = value

    @builtins.property
    def remaining_y_m(self):
        """Message field 'remaining_y_m'."""
        return self._remaining_y_m

    @remaining_y_m.setter
    def remaining_y_m(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'remaining_y_m' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'remaining_y_m' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._remaining_y_m = value

    @builtins.property
    def remaining_yaw_rad(self):
        """Message field 'remaining_yaw_rad'."""
        return self._remaining_yaw_rad

    @remaining_yaw_rad.setter
    def remaining_yaw_rad(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'remaining_yaw_rad' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'remaining_yaw_rad' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._remaining_yaw_rad = value

    @builtins.property
    def x_m(self):
        """Message field 'x_m'."""
        return self._x_m

    @x_m.setter
    def x_m(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'x_m' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'x_m' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._x_m = value

    @builtins.property
    def y_m(self):
        """Message field 'y_m'."""
        return self._y_m

    @y_m.setter
    def y_m(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'y_m' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'y_m' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._y_m = value

    @builtins.property
    def yaw_rad(self):
        """Message field 'yaw_rad'."""
        return self._yaw_rad

    @yaw_rad.setter
    def yaw_rad(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'yaw_rad' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'yaw_rad' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._yaw_rad = value

    @builtins.property
    def vx_mps(self):
        """Message field 'vx_mps'."""
        return self._vx_mps

    @vx_mps.setter
    def vx_mps(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'vx_mps' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'vx_mps' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._vx_mps = value

    @builtins.property
    def vy_mps(self):
        """Message field 'vy_mps'."""
        return self._vy_mps

    @vy_mps.setter
    def vy_mps(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'vy_mps' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'vy_mps' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._vy_mps = value

    @builtins.property
    def wz_rad_s(self):
        """Message field 'wz_rad_s'."""
        return self._wz_rad_s

    @wz_rad_s.setter
    def wz_rad_s(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'wz_rad_s' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'wz_rad_s' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._wz_rad_s = value

    @builtins.property
    def wheel_target_mps(self):
        """Message field 'wheel_target_mps'."""
        return self._wheel_target_mps

    @wheel_target_mps.setter
    def wheel_target_mps(self, value):
        if self._check_fields:
            if isinstance(value, numpy.ndarray):
                assert value.dtype == numpy.float32, \
                    "The 'wheel_target_mps' numpy.ndarray() must have the dtype of 'numpy.float32'"
                assert value.size == 4, \
                    "The 'wheel_target_mps' numpy.ndarray() must have a size of 4"
                self._wheel_target_mps = value
                return
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 len(value) == 4 and
                 all(isinstance(v, float) for v in value) and
                 all(not (val < -3.402823466e+38 or val > 3.402823466e+38) or math.isinf(val) for val in value)), \
                "The 'wheel_target_mps' field must be a set or sequence with length 4 and each value of type 'float' and each float in [-340282346600000016151267322115014000640.000000, 340282346600000016151267322115014000640.000000]"
        self._wheel_target_mps = numpy.array(value, dtype=numpy.float32)

    @builtins.property
    def wheel_measured_mps(self):
        """Message field 'wheel_measured_mps'."""
        return self._wheel_measured_mps

    @wheel_measured_mps.setter
    def wheel_measured_mps(self, value):
        if self._check_fields:
            if isinstance(value, numpy.ndarray):
                assert value.dtype == numpy.float32, \
                    "The 'wheel_measured_mps' numpy.ndarray() must have the dtype of 'numpy.float32'"
                assert value.size == 4, \
                    "The 'wheel_measured_mps' numpy.ndarray() must have a size of 4"
                self._wheel_measured_mps = value
                return
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 len(value) == 4 and
                 all(isinstance(v, float) for v in value) and
                 all(not (val < -3.402823466e+38 or val > 3.402823466e+38) or math.isinf(val) for val in value)), \
                "The 'wheel_measured_mps' field must be a set or sequence with length 4 and each value of type 'float' and each float in [-340282346600000016151267322115014000640.000000, 340282346600000016151267322115014000640.000000]"
        self._wheel_measured_mps = numpy.array(value, dtype=numpy.float32)

    @builtins.property
    def wheel_duty(self):
        """Message field 'wheel_duty'."""
        return self._wheel_duty

    @wheel_duty.setter
    def wheel_duty(self, value):
        if self._check_fields:
            if isinstance(value, numpy.ndarray):
                assert value.dtype == numpy.float32, \
                    "The 'wheel_duty' numpy.ndarray() must have the dtype of 'numpy.float32'"
                assert value.size == 4, \
                    "The 'wheel_duty' numpy.ndarray() must have a size of 4"
                self._wheel_duty = value
                return
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 len(value) == 4 and
                 all(isinstance(v, float) for v in value) and
                 all(not (val < -3.402823466e+38 or val > 3.402823466e+38) or math.isinf(val) for val in value)), \
                "The 'wheel_duty' field must be a set or sequence with length 4 and each value of type 'float' and each float in [-340282346600000016151267322115014000640.000000, 340282346600000016151267322115014000640.000000]"
        self._wheel_duty = numpy.array(value, dtype=numpy.float32)

    @builtins.property
    def wheel_encoder_count(self):
        """Message field 'wheel_encoder_count'."""
        return self._wheel_encoder_count

    @wheel_encoder_count.setter
    def wheel_encoder_count(self, value):
        if self._check_fields:
            if isinstance(value, numpy.ndarray):
                assert value.dtype == numpy.int32, \
                    "The 'wheel_encoder_count' numpy.ndarray() must have the dtype of 'numpy.int32'"
                assert value.size == 4, \
                    "The 'wheel_encoder_count' numpy.ndarray() must have a size of 4"
                self._wheel_encoder_count = value
                return
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 len(value) == 4 and
                 all(isinstance(v, int) for v in value) and
                 all(val >= -2147483648 and val < 2147483648 for val in value)), \
                "The 'wheel_encoder_count' field must be a set or sequence with length 4 and each value of type 'int' and each integer in [-2147483648, 2147483647]"
        self._wheel_encoder_count = numpy.array(value, dtype=numpy.int32)

# generated from rosidl_generator_py/resource/_idl.py.em
# with input from chassis_interfaces:msg/ServoCommand.idl
# generated code does not contain a copyright notice

# This is being done at the module level and not on the instance level to avoid looking
# for the same variable multiple times on each instance. This variable is not supposed to
# change during runtime so it makes sense to only look for it once.
from os import getenv

ros_python_check_fields = getenv('ROS_PYTHON_CHECK_FIELDS', default='')


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_ServoCommand(type):
    """Metaclass of message 'ServoCommand'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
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
                'chassis_interfaces.msg.ServoCommand')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__servo_command
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__servo_command
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__servo_command
            cls._TYPE_SUPPORT = module.type_support_msg__msg__servo_command
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__servo_command

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class ServoCommand(metaclass=Metaclass_ServoCommand):
    """Message class 'ServoCommand'."""

    __slots__ = [
        '_request_id',
        '_servo_id',
        '_angle_deg',
        '_speed_deg_s',
        '_check_fields',
    ]

    _fields_and_field_types = {
        'request_id': 'uint32',
        'servo_id': 'uint8',
        'angle_deg': 'uint16',
        'speed_deg_s': 'float',
    }

    # This attribute is used to store an rosidl_parser.definition variable
    # related to the data type of each of the components the message.
    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('uint32'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint16'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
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
        self.request_id = kwargs.get('request_id', int())
        self.servo_id = kwargs.get('servo_id', int())
        self.angle_deg = kwargs.get('angle_deg', int())
        self.speed_deg_s = kwargs.get('speed_deg_s', float())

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
        if self.request_id != other.request_id:
            return False
        if self.servo_id != other.servo_id:
            return False
        if self.angle_deg != other.angle_deg:
            return False
        if self.speed_deg_s != other.speed_deg_s:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def request_id(self):
        """Message field 'request_id'."""
        return self._request_id

    @request_id.setter
    def request_id(self, value):
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'request_id' field must be of type 'int'"
            assert value >= 0 and value < 4294967296, \
                "The 'request_id' field must be an unsigned integer in [0, 4294967295]"
        self._request_id = value

    @builtins.property
    def servo_id(self):
        """Message field 'servo_id'."""
        return self._servo_id

    @servo_id.setter
    def servo_id(self, value):
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'servo_id' field must be of type 'int'"
            assert value >= 0 and value < 256, \
                "The 'servo_id' field must be an unsigned integer in [0, 255]"
        self._servo_id = value

    @builtins.property
    def angle_deg(self):
        """Message field 'angle_deg'."""
        return self._angle_deg

    @angle_deg.setter
    def angle_deg(self, value):
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'angle_deg' field must be of type 'int'"
            assert value >= 0 and value < 65536, \
                "The 'angle_deg' field must be an unsigned integer in [0, 65535]"
        self._angle_deg = value

    @builtins.property
    def speed_deg_s(self):
        """Message field 'speed_deg_s'."""
        return self._speed_deg_s

    @speed_deg_s.setter
    def speed_deg_s(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'speed_deg_s' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'speed_deg_s' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._speed_deg_s = value

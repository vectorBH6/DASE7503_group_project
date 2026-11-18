// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from chassis_interfaces:msg/ServoCommand.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/servo_command.hpp"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__SERVO_COMMAND__STRUCT_HPP_
#define CHASSIS_INTERFACES__MSG__DETAIL__SERVO_COMMAND__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__chassis_interfaces__msg__ServoCommand __attribute__((deprecated))
#else
# define DEPRECATED__chassis_interfaces__msg__ServoCommand __declspec(deprecated)
#endif

namespace chassis_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct ServoCommand_
{
  using Type = ServoCommand_<ContainerAllocator>;

  explicit ServoCommand_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->request_id = 0ul;
      this->servo_id = 0;
      this->angle_deg = 0;
      this->speed_deg_s = 0.0f;
    }
  }

  explicit ServoCommand_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    (void)_alloc;
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->request_id = 0ul;
      this->servo_id = 0;
      this->angle_deg = 0;
      this->speed_deg_s = 0.0f;
    }
  }

  // field types and members
  using _request_id_type =
    uint32_t;
  _request_id_type request_id;
  using _servo_id_type =
    uint8_t;
  _servo_id_type servo_id;
  using _angle_deg_type =
    uint16_t;
  _angle_deg_type angle_deg;
  using _speed_deg_s_type =
    float;
  _speed_deg_s_type speed_deg_s;

  // setters for named parameter idiom
  Type & set__request_id(
    const uint32_t & _arg)
  {
    this->request_id = _arg;
    return *this;
  }
  Type & set__servo_id(
    const uint8_t & _arg)
  {
    this->servo_id = _arg;
    return *this;
  }
  Type & set__angle_deg(
    const uint16_t & _arg)
  {
    this->angle_deg = _arg;
    return *this;
  }
  Type & set__speed_deg_s(
    const float & _arg)
  {
    this->speed_deg_s = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    chassis_interfaces::msg::ServoCommand_<ContainerAllocator> *;
  using ConstRawPtr =
    const chassis_interfaces::msg::ServoCommand_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<chassis_interfaces::msg::ServoCommand_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<chassis_interfaces::msg::ServoCommand_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      chassis_interfaces::msg::ServoCommand_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<chassis_interfaces::msg::ServoCommand_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      chassis_interfaces::msg::ServoCommand_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<chassis_interfaces::msg::ServoCommand_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<chassis_interfaces::msg::ServoCommand_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<chassis_interfaces::msg::ServoCommand_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__chassis_interfaces__msg__ServoCommand
    std::shared_ptr<chassis_interfaces::msg::ServoCommand_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__chassis_interfaces__msg__ServoCommand
    std::shared_ptr<chassis_interfaces::msg::ServoCommand_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ServoCommand_ & other) const
  {
    if (this->request_id != other.request_id) {
      return false;
    }
    if (this->servo_id != other.servo_id) {
      return false;
    }
    if (this->angle_deg != other.angle_deg) {
      return false;
    }
    if (this->speed_deg_s != other.speed_deg_s) {
      return false;
    }
    return true;
  }
  bool operator!=(const ServoCommand_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ServoCommand_

// alias to use template instance with default allocator
using ServoCommand =
  chassis_interfaces::msg::ServoCommand_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace chassis_interfaces

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__SERVO_COMMAND__STRUCT_HPP_

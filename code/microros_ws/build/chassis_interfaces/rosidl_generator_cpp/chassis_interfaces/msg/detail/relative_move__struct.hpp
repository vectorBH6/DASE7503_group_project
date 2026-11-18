// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from chassis_interfaces:msg/RelativeMove.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/relative_move.hpp"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__STRUCT_HPP_
#define CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__chassis_interfaces__msg__RelativeMove __attribute__((deprecated))
#else
# define DEPRECATED__chassis_interfaces__msg__RelativeMove __declspec(deprecated)
#endif

namespace chassis_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct RelativeMove_
{
  using Type = RelativeMove_<ContainerAllocator>;

  explicit RelativeMove_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->request_id = 0ul;
      this->dx_m = 0.0f;
      this->dy_m = 0.0f;
      this->dyaw_rad = 0.0f;
      this->max_linear_speed_mps = 0.0f;
      this->max_angular_speed_rad_s = 0.0f;
      this->timeout_ms = 0ul;
    }
  }

  explicit RelativeMove_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    (void)_alloc;
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->request_id = 0ul;
      this->dx_m = 0.0f;
      this->dy_m = 0.0f;
      this->dyaw_rad = 0.0f;
      this->max_linear_speed_mps = 0.0f;
      this->max_angular_speed_rad_s = 0.0f;
      this->timeout_ms = 0ul;
    }
  }

  // field types and members
  using _request_id_type =
    uint32_t;
  _request_id_type request_id;
  using _dx_m_type =
    float;
  _dx_m_type dx_m;
  using _dy_m_type =
    float;
  _dy_m_type dy_m;
  using _dyaw_rad_type =
    float;
  _dyaw_rad_type dyaw_rad;
  using _max_linear_speed_mps_type =
    float;
  _max_linear_speed_mps_type max_linear_speed_mps;
  using _max_angular_speed_rad_s_type =
    float;
  _max_angular_speed_rad_s_type max_angular_speed_rad_s;
  using _timeout_ms_type =
    uint32_t;
  _timeout_ms_type timeout_ms;

  // setters for named parameter idiom
  Type & set__request_id(
    const uint32_t & _arg)
  {
    this->request_id = _arg;
    return *this;
  }
  Type & set__dx_m(
    const float & _arg)
  {
    this->dx_m = _arg;
    return *this;
  }
  Type & set__dy_m(
    const float & _arg)
  {
    this->dy_m = _arg;
    return *this;
  }
  Type & set__dyaw_rad(
    const float & _arg)
  {
    this->dyaw_rad = _arg;
    return *this;
  }
  Type & set__max_linear_speed_mps(
    const float & _arg)
  {
    this->max_linear_speed_mps = _arg;
    return *this;
  }
  Type & set__max_angular_speed_rad_s(
    const float & _arg)
  {
    this->max_angular_speed_rad_s = _arg;
    return *this;
  }
  Type & set__timeout_ms(
    const uint32_t & _arg)
  {
    this->timeout_ms = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    chassis_interfaces::msg::RelativeMove_<ContainerAllocator> *;
  using ConstRawPtr =
    const chassis_interfaces::msg::RelativeMove_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<chassis_interfaces::msg::RelativeMove_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<chassis_interfaces::msg::RelativeMove_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      chassis_interfaces::msg::RelativeMove_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<chassis_interfaces::msg::RelativeMove_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      chassis_interfaces::msg::RelativeMove_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<chassis_interfaces::msg::RelativeMove_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<chassis_interfaces::msg::RelativeMove_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<chassis_interfaces::msg::RelativeMove_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__chassis_interfaces__msg__RelativeMove
    std::shared_ptr<chassis_interfaces::msg::RelativeMove_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__chassis_interfaces__msg__RelativeMove
    std::shared_ptr<chassis_interfaces::msg::RelativeMove_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const RelativeMove_ & other) const
  {
    if (this->request_id != other.request_id) {
      return false;
    }
    if (this->dx_m != other.dx_m) {
      return false;
    }
    if (this->dy_m != other.dy_m) {
      return false;
    }
    if (this->dyaw_rad != other.dyaw_rad) {
      return false;
    }
    if (this->max_linear_speed_mps != other.max_linear_speed_mps) {
      return false;
    }
    if (this->max_angular_speed_rad_s != other.max_angular_speed_rad_s) {
      return false;
    }
    if (this->timeout_ms != other.timeout_ms) {
      return false;
    }
    return true;
  }
  bool operator!=(const RelativeMove_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct RelativeMove_

// alias to use template instance with default allocator
using RelativeMove =
  chassis_interfaces::msg::RelativeMove_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace chassis_interfaces

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__STRUCT_HPP_

// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from chassis_interfaces:msg/ChassisStatus.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/chassis_status.hpp"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__STRUCT_HPP_
#define CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__chassis_interfaces__msg__ChassisStatus __attribute__((deprecated))
#else
# define DEPRECATED__chassis_interfaces__msg__ChassisStatus __declspec(deprecated)
#endif

namespace chassis_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct ChassisStatus_
{
  using Type = ChassisStatus_<ContainerAllocator>;

  explicit ChassisStatus_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->last_command_id = 0ul;
      this->last_command_result = 0;
      this->last_command_error = 0l;
      this->action_id = 0ul;
      this->action_state = 0;
      this->fault = 0;
      this->emergency_stopped = false;
      this->remaining_x_m = 0.0f;
      this->remaining_y_m = 0.0f;
      this->remaining_yaw_rad = 0.0f;
      this->x_m = 0.0;
      this->y_m = 0.0;
      this->yaw_rad = 0.0;
      this->vx_mps = 0.0f;
      this->vy_mps = 0.0f;
      this->wz_rad_s = 0.0f;
      std::fill<typename std::array<float, 4>::iterator, float>(this->wheel_target_mps.begin(), this->wheel_target_mps.end(), 0.0f);
      std::fill<typename std::array<float, 4>::iterator, float>(this->wheel_measured_mps.begin(), this->wheel_measured_mps.end(), 0.0f);
      std::fill<typename std::array<float, 4>::iterator, float>(this->wheel_duty.begin(), this->wheel_duty.end(), 0.0f);
      std::fill<typename std::array<int32_t, 4>::iterator, int32_t>(this->wheel_encoder_count.begin(), this->wheel_encoder_count.end(), 0l);
    }
  }

  explicit ChassisStatus_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : wheel_target_mps(_alloc),
    wheel_measured_mps(_alloc),
    wheel_duty(_alloc),
    wheel_encoder_count(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->last_command_id = 0ul;
      this->last_command_result = 0;
      this->last_command_error = 0l;
      this->action_id = 0ul;
      this->action_state = 0;
      this->fault = 0;
      this->emergency_stopped = false;
      this->remaining_x_m = 0.0f;
      this->remaining_y_m = 0.0f;
      this->remaining_yaw_rad = 0.0f;
      this->x_m = 0.0;
      this->y_m = 0.0;
      this->yaw_rad = 0.0;
      this->vx_mps = 0.0f;
      this->vy_mps = 0.0f;
      this->wz_rad_s = 0.0f;
      std::fill<typename std::array<float, 4>::iterator, float>(this->wheel_target_mps.begin(), this->wheel_target_mps.end(), 0.0f);
      std::fill<typename std::array<float, 4>::iterator, float>(this->wheel_measured_mps.begin(), this->wheel_measured_mps.end(), 0.0f);
      std::fill<typename std::array<float, 4>::iterator, float>(this->wheel_duty.begin(), this->wheel_duty.end(), 0.0f);
      std::fill<typename std::array<int32_t, 4>::iterator, int32_t>(this->wheel_encoder_count.begin(), this->wheel_encoder_count.end(), 0l);
    }
  }

  // field types and members
  using _last_command_id_type =
    uint32_t;
  _last_command_id_type last_command_id;
  using _last_command_result_type =
    uint8_t;
  _last_command_result_type last_command_result;
  using _last_command_error_type =
    int32_t;
  _last_command_error_type last_command_error;
  using _action_id_type =
    uint32_t;
  _action_id_type action_id;
  using _action_state_type =
    uint8_t;
  _action_state_type action_state;
  using _fault_type =
    uint8_t;
  _fault_type fault;
  using _emergency_stopped_type =
    bool;
  _emergency_stopped_type emergency_stopped;
  using _remaining_x_m_type =
    float;
  _remaining_x_m_type remaining_x_m;
  using _remaining_y_m_type =
    float;
  _remaining_y_m_type remaining_y_m;
  using _remaining_yaw_rad_type =
    float;
  _remaining_yaw_rad_type remaining_yaw_rad;
  using _x_m_type =
    double;
  _x_m_type x_m;
  using _y_m_type =
    double;
  _y_m_type y_m;
  using _yaw_rad_type =
    double;
  _yaw_rad_type yaw_rad;
  using _vx_mps_type =
    float;
  _vx_mps_type vx_mps;
  using _vy_mps_type =
    float;
  _vy_mps_type vy_mps;
  using _wz_rad_s_type =
    float;
  _wz_rad_s_type wz_rad_s;
  using _wheel_target_mps_type =
    std::array<float, 4>;
  _wheel_target_mps_type wheel_target_mps;
  using _wheel_measured_mps_type =
    std::array<float, 4>;
  _wheel_measured_mps_type wheel_measured_mps;
  using _wheel_duty_type =
    std::array<float, 4>;
  _wheel_duty_type wheel_duty;
  using _wheel_encoder_count_type =
    std::array<int32_t, 4>;
  _wheel_encoder_count_type wheel_encoder_count;

  // setters for named parameter idiom
  Type & set__last_command_id(
    const uint32_t & _arg)
  {
    this->last_command_id = _arg;
    return *this;
  }
  Type & set__last_command_result(
    const uint8_t & _arg)
  {
    this->last_command_result = _arg;
    return *this;
  }
  Type & set__last_command_error(
    const int32_t & _arg)
  {
    this->last_command_error = _arg;
    return *this;
  }
  Type & set__action_id(
    const uint32_t & _arg)
  {
    this->action_id = _arg;
    return *this;
  }
  Type & set__action_state(
    const uint8_t & _arg)
  {
    this->action_state = _arg;
    return *this;
  }
  Type & set__fault(
    const uint8_t & _arg)
  {
    this->fault = _arg;
    return *this;
  }
  Type & set__emergency_stopped(
    const bool & _arg)
  {
    this->emergency_stopped = _arg;
    return *this;
  }
  Type & set__remaining_x_m(
    const float & _arg)
  {
    this->remaining_x_m = _arg;
    return *this;
  }
  Type & set__remaining_y_m(
    const float & _arg)
  {
    this->remaining_y_m = _arg;
    return *this;
  }
  Type & set__remaining_yaw_rad(
    const float & _arg)
  {
    this->remaining_yaw_rad = _arg;
    return *this;
  }
  Type & set__x_m(
    const double & _arg)
  {
    this->x_m = _arg;
    return *this;
  }
  Type & set__y_m(
    const double & _arg)
  {
    this->y_m = _arg;
    return *this;
  }
  Type & set__yaw_rad(
    const double & _arg)
  {
    this->yaw_rad = _arg;
    return *this;
  }
  Type & set__vx_mps(
    const float & _arg)
  {
    this->vx_mps = _arg;
    return *this;
  }
  Type & set__vy_mps(
    const float & _arg)
  {
    this->vy_mps = _arg;
    return *this;
  }
  Type & set__wz_rad_s(
    const float & _arg)
  {
    this->wz_rad_s = _arg;
    return *this;
  }
  Type & set__wheel_target_mps(
    const std::array<float, 4> & _arg)
  {
    this->wheel_target_mps = _arg;
    return *this;
  }
  Type & set__wheel_measured_mps(
    const std::array<float, 4> & _arg)
  {
    this->wheel_measured_mps = _arg;
    return *this;
  }
  Type & set__wheel_duty(
    const std::array<float, 4> & _arg)
  {
    this->wheel_duty = _arg;
    return *this;
  }
  Type & set__wheel_encoder_count(
    const std::array<int32_t, 4> & _arg)
  {
    this->wheel_encoder_count = _arg;
    return *this;
  }

  // constant declarations
  static constexpr uint8_t COMMAND_NONE =
    0u;
  static constexpr uint8_t COMMAND_ACCEPTED =
    1u;
  static constexpr uint8_t COMMAND_REJECTED =
    2u;
  static constexpr uint8_t ACTION_IDLE =
    0u;
  static constexpr uint8_t ACTION_RUNNING =
    1u;
  static constexpr uint8_t ACTION_SUCCEEDED =
    2u;
  static constexpr uint8_t ACTION_CANCELLED =
    3u;
  static constexpr uint8_t ACTION_TIMED_OUT =
    4u;
  static constexpr uint8_t ACTION_FAULT =
    5u;
  static constexpr uint8_t FAULT_NONE =
    0u;
  static constexpr uint8_t FAULT_ENCODER_READ =
    1u;
  static constexpr uint8_t FAULT_MOTOR_OUTPUT =
    2u;

  // pointer types
  using RawPtr =
    chassis_interfaces::msg::ChassisStatus_<ContainerAllocator> *;
  using ConstRawPtr =
    const chassis_interfaces::msg::ChassisStatus_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<chassis_interfaces::msg::ChassisStatus_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<chassis_interfaces::msg::ChassisStatus_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      chassis_interfaces::msg::ChassisStatus_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<chassis_interfaces::msg::ChassisStatus_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      chassis_interfaces::msg::ChassisStatus_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<chassis_interfaces::msg::ChassisStatus_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<chassis_interfaces::msg::ChassisStatus_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<chassis_interfaces::msg::ChassisStatus_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__chassis_interfaces__msg__ChassisStatus
    std::shared_ptr<chassis_interfaces::msg::ChassisStatus_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__chassis_interfaces__msg__ChassisStatus
    std::shared_ptr<chassis_interfaces::msg::ChassisStatus_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ChassisStatus_ & other) const
  {
    if (this->last_command_id != other.last_command_id) {
      return false;
    }
    if (this->last_command_result != other.last_command_result) {
      return false;
    }
    if (this->last_command_error != other.last_command_error) {
      return false;
    }
    if (this->action_id != other.action_id) {
      return false;
    }
    if (this->action_state != other.action_state) {
      return false;
    }
    if (this->fault != other.fault) {
      return false;
    }
    if (this->emergency_stopped != other.emergency_stopped) {
      return false;
    }
    if (this->remaining_x_m != other.remaining_x_m) {
      return false;
    }
    if (this->remaining_y_m != other.remaining_y_m) {
      return false;
    }
    if (this->remaining_yaw_rad != other.remaining_yaw_rad) {
      return false;
    }
    if (this->x_m != other.x_m) {
      return false;
    }
    if (this->y_m != other.y_m) {
      return false;
    }
    if (this->yaw_rad != other.yaw_rad) {
      return false;
    }
    if (this->vx_mps != other.vx_mps) {
      return false;
    }
    if (this->vy_mps != other.vy_mps) {
      return false;
    }
    if (this->wz_rad_s != other.wz_rad_s) {
      return false;
    }
    if (this->wheel_target_mps != other.wheel_target_mps) {
      return false;
    }
    if (this->wheel_measured_mps != other.wheel_measured_mps) {
      return false;
    }
    if (this->wheel_duty != other.wheel_duty) {
      return false;
    }
    if (this->wheel_encoder_count != other.wheel_encoder_count) {
      return false;
    }
    return true;
  }
  bool operator!=(const ChassisStatus_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ChassisStatus_

// alias to use template instance with default allocator
using ChassisStatus =
  chassis_interfaces::msg::ChassisStatus_<std::allocator<void>>;

// constant definitions
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::COMMAND_NONE;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::COMMAND_ACCEPTED;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::COMMAND_REJECTED;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::ACTION_IDLE;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::ACTION_RUNNING;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::ACTION_SUCCEEDED;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::ACTION_CANCELLED;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::ACTION_TIMED_OUT;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::ACTION_FAULT;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::FAULT_NONE;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::FAULT_ENCODER_READ;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ChassisStatus_<ContainerAllocator>::FAULT_MOTOR_OUTPUT;
#endif  // __cplusplus < 201703L

}  // namespace msg

}  // namespace chassis_interfaces

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__STRUCT_HPP_

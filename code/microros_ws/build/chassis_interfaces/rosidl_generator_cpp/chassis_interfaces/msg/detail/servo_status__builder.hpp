// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from chassis_interfaces:msg/ServoStatus.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/servo_status.hpp"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__SERVO_STATUS__BUILDER_HPP_
#define CHASSIS_INTERFACES__MSG__DETAIL__SERVO_STATUS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "chassis_interfaces/msg/detail/servo_status__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace chassis_interfaces
{

namespace msg
{

namespace builder
{

class Init_ServoStatus_error_code
{
public:
  explicit Init_ServoStatus_error_code(::chassis_interfaces::msg::ServoStatus & msg)
  : msg_(msg)
  {}
  ::chassis_interfaces::msg::ServoStatus error_code(::chassis_interfaces::msg::ServoStatus::_error_code_type arg)
  {
    msg_.error_code = std::move(arg);
    return std::move(msg_);
  }

private:
  ::chassis_interfaces::msg::ServoStatus msg_;
};

class Init_ServoStatus_accepted
{
public:
  explicit Init_ServoStatus_accepted(::chassis_interfaces::msg::ServoStatus & msg)
  : msg_(msg)
  {}
  Init_ServoStatus_error_code accepted(::chassis_interfaces::msg::ServoStatus::_accepted_type arg)
  {
    msg_.accepted = std::move(arg);
    return Init_ServoStatus_error_code(msg_);
  }

private:
  ::chassis_interfaces::msg::ServoStatus msg_;
};

class Init_ServoStatus_pulse_us
{
public:
  explicit Init_ServoStatus_pulse_us(::chassis_interfaces::msg::ServoStatus & msg)
  : msg_(msg)
  {}
  Init_ServoStatus_accepted pulse_us(::chassis_interfaces::msg::ServoStatus::_pulse_us_type arg)
  {
    msg_.pulse_us = std::move(arg);
    return Init_ServoStatus_accepted(msg_);
  }

private:
  ::chassis_interfaces::msg::ServoStatus msg_;
};

class Init_ServoStatus_angle_deg
{
public:
  explicit Init_ServoStatus_angle_deg(::chassis_interfaces::msg::ServoStatus & msg)
  : msg_(msg)
  {}
  Init_ServoStatus_pulse_us angle_deg(::chassis_interfaces::msg::ServoStatus::_angle_deg_type arg)
  {
    msg_.angle_deg = std::move(arg);
    return Init_ServoStatus_pulse_us(msg_);
  }

private:
  ::chassis_interfaces::msg::ServoStatus msg_;
};

class Init_ServoStatus_servo_id
{
public:
  explicit Init_ServoStatus_servo_id(::chassis_interfaces::msg::ServoStatus & msg)
  : msg_(msg)
  {}
  Init_ServoStatus_angle_deg servo_id(::chassis_interfaces::msg::ServoStatus::_servo_id_type arg)
  {
    msg_.servo_id = std::move(arg);
    return Init_ServoStatus_angle_deg(msg_);
  }

private:
  ::chassis_interfaces::msg::ServoStatus msg_;
};

class Init_ServoStatus_request_id
{
public:
  Init_ServoStatus_request_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ServoStatus_servo_id request_id(::chassis_interfaces::msg::ServoStatus::_request_id_type arg)
  {
    msg_.request_id = std::move(arg);
    return Init_ServoStatus_servo_id(msg_);
  }

private:
  ::chassis_interfaces::msg::ServoStatus msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::chassis_interfaces::msg::ServoStatus>()
{
  return chassis_interfaces::msg::builder::Init_ServoStatus_request_id();
}

}  // namespace chassis_interfaces

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__SERVO_STATUS__BUILDER_HPP_

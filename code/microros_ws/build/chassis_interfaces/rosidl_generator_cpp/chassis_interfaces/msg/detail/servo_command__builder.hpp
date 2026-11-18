// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from chassis_interfaces:msg/ServoCommand.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/servo_command.hpp"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__SERVO_COMMAND__BUILDER_HPP_
#define CHASSIS_INTERFACES__MSG__DETAIL__SERVO_COMMAND__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "chassis_interfaces/msg/detail/servo_command__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace chassis_interfaces
{

namespace msg
{

namespace builder
{

class Init_ServoCommand_speed_deg_s
{
public:
  explicit Init_ServoCommand_speed_deg_s(::chassis_interfaces::msg::ServoCommand & msg)
  : msg_(msg)
  {}
  ::chassis_interfaces::msg::ServoCommand speed_deg_s(::chassis_interfaces::msg::ServoCommand::_speed_deg_s_type arg)
  {
    msg_.speed_deg_s = std::move(arg);
    return std::move(msg_);
  }

private:
  ::chassis_interfaces::msg::ServoCommand msg_;
};

class Init_ServoCommand_angle_deg
{
public:
  explicit Init_ServoCommand_angle_deg(::chassis_interfaces::msg::ServoCommand & msg)
  : msg_(msg)
  {}
  Init_ServoCommand_speed_deg_s angle_deg(::chassis_interfaces::msg::ServoCommand::_angle_deg_type arg)
  {
    msg_.angle_deg = std::move(arg);
    return Init_ServoCommand_speed_deg_s(msg_);
  }

private:
  ::chassis_interfaces::msg::ServoCommand msg_;
};

class Init_ServoCommand_servo_id
{
public:
  explicit Init_ServoCommand_servo_id(::chassis_interfaces::msg::ServoCommand & msg)
  : msg_(msg)
  {}
  Init_ServoCommand_angle_deg servo_id(::chassis_interfaces::msg::ServoCommand::_servo_id_type arg)
  {
    msg_.servo_id = std::move(arg);
    return Init_ServoCommand_angle_deg(msg_);
  }

private:
  ::chassis_interfaces::msg::ServoCommand msg_;
};

class Init_ServoCommand_request_id
{
public:
  Init_ServoCommand_request_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ServoCommand_servo_id request_id(::chassis_interfaces::msg::ServoCommand::_request_id_type arg)
  {
    msg_.request_id = std::move(arg);
    return Init_ServoCommand_servo_id(msg_);
  }

private:
  ::chassis_interfaces::msg::ServoCommand msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::chassis_interfaces::msg::ServoCommand>()
{
  return chassis_interfaces::msg::builder::Init_ServoCommand_request_id();
}

}  // namespace chassis_interfaces

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__SERVO_COMMAND__BUILDER_HPP_

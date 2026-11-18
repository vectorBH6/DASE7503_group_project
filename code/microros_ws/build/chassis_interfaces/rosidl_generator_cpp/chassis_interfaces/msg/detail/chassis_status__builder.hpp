// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from chassis_interfaces:msg/ChassisStatus.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/chassis_status.hpp"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__BUILDER_HPP_
#define CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "chassis_interfaces/msg/detail/chassis_status__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace chassis_interfaces
{

namespace msg
{

namespace builder
{

class Init_ChassisStatus_wheel_encoder_count
{
public:
  explicit Init_ChassisStatus_wheel_encoder_count(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  ::chassis_interfaces::msg::ChassisStatus wheel_encoder_count(::chassis_interfaces::msg::ChassisStatus::_wheel_encoder_count_type arg)
  {
    msg_.wheel_encoder_count = std::move(arg);
    return std::move(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_wheel_duty
{
public:
  explicit Init_ChassisStatus_wheel_duty(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_wheel_encoder_count wheel_duty(::chassis_interfaces::msg::ChassisStatus::_wheel_duty_type arg)
  {
    msg_.wheel_duty = std::move(arg);
    return Init_ChassisStatus_wheel_encoder_count(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_wheel_measured_mps
{
public:
  explicit Init_ChassisStatus_wheel_measured_mps(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_wheel_duty wheel_measured_mps(::chassis_interfaces::msg::ChassisStatus::_wheel_measured_mps_type arg)
  {
    msg_.wheel_measured_mps = std::move(arg);
    return Init_ChassisStatus_wheel_duty(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_wheel_target_mps
{
public:
  explicit Init_ChassisStatus_wheel_target_mps(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_wheel_measured_mps wheel_target_mps(::chassis_interfaces::msg::ChassisStatus::_wheel_target_mps_type arg)
  {
    msg_.wheel_target_mps = std::move(arg);
    return Init_ChassisStatus_wheel_measured_mps(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_wz_rad_s
{
public:
  explicit Init_ChassisStatus_wz_rad_s(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_wheel_target_mps wz_rad_s(::chassis_interfaces::msg::ChassisStatus::_wz_rad_s_type arg)
  {
    msg_.wz_rad_s = std::move(arg);
    return Init_ChassisStatus_wheel_target_mps(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_vy_mps
{
public:
  explicit Init_ChassisStatus_vy_mps(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_wz_rad_s vy_mps(::chassis_interfaces::msg::ChassisStatus::_vy_mps_type arg)
  {
    msg_.vy_mps = std::move(arg);
    return Init_ChassisStatus_wz_rad_s(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_vx_mps
{
public:
  explicit Init_ChassisStatus_vx_mps(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_vy_mps vx_mps(::chassis_interfaces::msg::ChassisStatus::_vx_mps_type arg)
  {
    msg_.vx_mps = std::move(arg);
    return Init_ChassisStatus_vy_mps(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_yaw_rad
{
public:
  explicit Init_ChassisStatus_yaw_rad(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_vx_mps yaw_rad(::chassis_interfaces::msg::ChassisStatus::_yaw_rad_type arg)
  {
    msg_.yaw_rad = std::move(arg);
    return Init_ChassisStatus_vx_mps(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_y_m
{
public:
  explicit Init_ChassisStatus_y_m(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_yaw_rad y_m(::chassis_interfaces::msg::ChassisStatus::_y_m_type arg)
  {
    msg_.y_m = std::move(arg);
    return Init_ChassisStatus_yaw_rad(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_x_m
{
public:
  explicit Init_ChassisStatus_x_m(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_y_m x_m(::chassis_interfaces::msg::ChassisStatus::_x_m_type arg)
  {
    msg_.x_m = std::move(arg);
    return Init_ChassisStatus_y_m(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_remaining_yaw_rad
{
public:
  explicit Init_ChassisStatus_remaining_yaw_rad(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_x_m remaining_yaw_rad(::chassis_interfaces::msg::ChassisStatus::_remaining_yaw_rad_type arg)
  {
    msg_.remaining_yaw_rad = std::move(arg);
    return Init_ChassisStatus_x_m(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_remaining_y_m
{
public:
  explicit Init_ChassisStatus_remaining_y_m(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_remaining_yaw_rad remaining_y_m(::chassis_interfaces::msg::ChassisStatus::_remaining_y_m_type arg)
  {
    msg_.remaining_y_m = std::move(arg);
    return Init_ChassisStatus_remaining_yaw_rad(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_remaining_x_m
{
public:
  explicit Init_ChassisStatus_remaining_x_m(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_remaining_y_m remaining_x_m(::chassis_interfaces::msg::ChassisStatus::_remaining_x_m_type arg)
  {
    msg_.remaining_x_m = std::move(arg);
    return Init_ChassisStatus_remaining_y_m(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_emergency_stopped
{
public:
  explicit Init_ChassisStatus_emergency_stopped(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_remaining_x_m emergency_stopped(::chassis_interfaces::msg::ChassisStatus::_emergency_stopped_type arg)
  {
    msg_.emergency_stopped = std::move(arg);
    return Init_ChassisStatus_remaining_x_m(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_fault
{
public:
  explicit Init_ChassisStatus_fault(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_emergency_stopped fault(::chassis_interfaces::msg::ChassisStatus::_fault_type arg)
  {
    msg_.fault = std::move(arg);
    return Init_ChassisStatus_emergency_stopped(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_action_state
{
public:
  explicit Init_ChassisStatus_action_state(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_fault action_state(::chassis_interfaces::msg::ChassisStatus::_action_state_type arg)
  {
    msg_.action_state = std::move(arg);
    return Init_ChassisStatus_fault(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_action_id
{
public:
  explicit Init_ChassisStatus_action_id(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_action_state action_id(::chassis_interfaces::msg::ChassisStatus::_action_id_type arg)
  {
    msg_.action_id = std::move(arg);
    return Init_ChassisStatus_action_state(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_last_command_error
{
public:
  explicit Init_ChassisStatus_last_command_error(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_action_id last_command_error(::chassis_interfaces::msg::ChassisStatus::_last_command_error_type arg)
  {
    msg_.last_command_error = std::move(arg);
    return Init_ChassisStatus_action_id(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_last_command_result
{
public:
  explicit Init_ChassisStatus_last_command_result(::chassis_interfaces::msg::ChassisStatus & msg)
  : msg_(msg)
  {}
  Init_ChassisStatus_last_command_error last_command_result(::chassis_interfaces::msg::ChassisStatus::_last_command_result_type arg)
  {
    msg_.last_command_result = std::move(arg);
    return Init_ChassisStatus_last_command_error(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

class Init_ChassisStatus_last_command_id
{
public:
  Init_ChassisStatus_last_command_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ChassisStatus_last_command_result last_command_id(::chassis_interfaces::msg::ChassisStatus::_last_command_id_type arg)
  {
    msg_.last_command_id = std::move(arg);
    return Init_ChassisStatus_last_command_result(msg_);
  }

private:
  ::chassis_interfaces::msg::ChassisStatus msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::chassis_interfaces::msg::ChassisStatus>()
{
  return chassis_interfaces::msg::builder::Init_ChassisStatus_last_command_id();
}

}  // namespace chassis_interfaces

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__BUILDER_HPP_

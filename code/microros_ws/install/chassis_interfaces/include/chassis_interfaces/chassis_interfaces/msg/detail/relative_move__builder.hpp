// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from chassis_interfaces:msg/RelativeMove.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/relative_move.hpp"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__BUILDER_HPP_
#define CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "chassis_interfaces/msg/detail/relative_move__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace chassis_interfaces
{

namespace msg
{

namespace builder
{

class Init_RelativeMove_timeout_ms
{
public:
  explicit Init_RelativeMove_timeout_ms(::chassis_interfaces::msg::RelativeMove & msg)
  : msg_(msg)
  {}
  ::chassis_interfaces::msg::RelativeMove timeout_ms(::chassis_interfaces::msg::RelativeMove::_timeout_ms_type arg)
  {
    msg_.timeout_ms = std::move(arg);
    return std::move(msg_);
  }

private:
  ::chassis_interfaces::msg::RelativeMove msg_;
};

class Init_RelativeMove_max_angular_speed_rad_s
{
public:
  explicit Init_RelativeMove_max_angular_speed_rad_s(::chassis_interfaces::msg::RelativeMove & msg)
  : msg_(msg)
  {}
  Init_RelativeMove_timeout_ms max_angular_speed_rad_s(::chassis_interfaces::msg::RelativeMove::_max_angular_speed_rad_s_type arg)
  {
    msg_.max_angular_speed_rad_s = std::move(arg);
    return Init_RelativeMove_timeout_ms(msg_);
  }

private:
  ::chassis_interfaces::msg::RelativeMove msg_;
};

class Init_RelativeMove_max_linear_speed_mps
{
public:
  explicit Init_RelativeMove_max_linear_speed_mps(::chassis_interfaces::msg::RelativeMove & msg)
  : msg_(msg)
  {}
  Init_RelativeMove_max_angular_speed_rad_s max_linear_speed_mps(::chassis_interfaces::msg::RelativeMove::_max_linear_speed_mps_type arg)
  {
    msg_.max_linear_speed_mps = std::move(arg);
    return Init_RelativeMove_max_angular_speed_rad_s(msg_);
  }

private:
  ::chassis_interfaces::msg::RelativeMove msg_;
};

class Init_RelativeMove_dyaw_rad
{
public:
  explicit Init_RelativeMove_dyaw_rad(::chassis_interfaces::msg::RelativeMove & msg)
  : msg_(msg)
  {}
  Init_RelativeMove_max_linear_speed_mps dyaw_rad(::chassis_interfaces::msg::RelativeMove::_dyaw_rad_type arg)
  {
    msg_.dyaw_rad = std::move(arg);
    return Init_RelativeMove_max_linear_speed_mps(msg_);
  }

private:
  ::chassis_interfaces::msg::RelativeMove msg_;
};

class Init_RelativeMove_dy_m
{
public:
  explicit Init_RelativeMove_dy_m(::chassis_interfaces::msg::RelativeMove & msg)
  : msg_(msg)
  {}
  Init_RelativeMove_dyaw_rad dy_m(::chassis_interfaces::msg::RelativeMove::_dy_m_type arg)
  {
    msg_.dy_m = std::move(arg);
    return Init_RelativeMove_dyaw_rad(msg_);
  }

private:
  ::chassis_interfaces::msg::RelativeMove msg_;
};

class Init_RelativeMove_dx_m
{
public:
  explicit Init_RelativeMove_dx_m(::chassis_interfaces::msg::RelativeMove & msg)
  : msg_(msg)
  {}
  Init_RelativeMove_dy_m dx_m(::chassis_interfaces::msg::RelativeMove::_dx_m_type arg)
  {
    msg_.dx_m = std::move(arg);
    return Init_RelativeMove_dy_m(msg_);
  }

private:
  ::chassis_interfaces::msg::RelativeMove msg_;
};

class Init_RelativeMove_request_id
{
public:
  Init_RelativeMove_request_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_RelativeMove_dx_m request_id(::chassis_interfaces::msg::RelativeMove::_request_id_type arg)
  {
    msg_.request_id = std::move(arg);
    return Init_RelativeMove_dx_m(msg_);
  }

private:
  ::chassis_interfaces::msg::RelativeMove msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::chassis_interfaces::msg::RelativeMove>()
{
  return chassis_interfaces::msg::builder::Init_RelativeMove_request_id();
}

}  // namespace chassis_interfaces

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__BUILDER_HPP_

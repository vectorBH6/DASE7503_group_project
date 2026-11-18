// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from chassis_interfaces:msg/RelativeMove.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/relative_move.hpp"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__TRAITS_HPP_
#define CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "chassis_interfaces/msg/detail/relative_move__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace chassis_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const RelativeMove & msg,
  std::ostream & out)
{
  out << "{";
  // member: request_id
  {
    out << "request_id: ";
    rosidl_generator_traits::value_to_yaml(msg.request_id, out);
    out << ", ";
  }

  // member: dx_m
  {
    out << "dx_m: ";
    rosidl_generator_traits::value_to_yaml(msg.dx_m, out);
    out << ", ";
  }

  // member: dy_m
  {
    out << "dy_m: ";
    rosidl_generator_traits::value_to_yaml(msg.dy_m, out);
    out << ", ";
  }

  // member: dyaw_rad
  {
    out << "dyaw_rad: ";
    rosidl_generator_traits::value_to_yaml(msg.dyaw_rad, out);
    out << ", ";
  }

  // member: max_linear_speed_mps
  {
    out << "max_linear_speed_mps: ";
    rosidl_generator_traits::value_to_yaml(msg.max_linear_speed_mps, out);
    out << ", ";
  }

  // member: max_angular_speed_rad_s
  {
    out << "max_angular_speed_rad_s: ";
    rosidl_generator_traits::value_to_yaml(msg.max_angular_speed_rad_s, out);
    out << ", ";
  }

  // member: timeout_ms
  {
    out << "timeout_ms: ";
    rosidl_generator_traits::value_to_yaml(msg.timeout_ms, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const RelativeMove & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: request_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "request_id: ";
    rosidl_generator_traits::value_to_yaml(msg.request_id, out);
    out << "\n";
  }

  // member: dx_m
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "dx_m: ";
    rosidl_generator_traits::value_to_yaml(msg.dx_m, out);
    out << "\n";
  }

  // member: dy_m
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "dy_m: ";
    rosidl_generator_traits::value_to_yaml(msg.dy_m, out);
    out << "\n";
  }

  // member: dyaw_rad
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "dyaw_rad: ";
    rosidl_generator_traits::value_to_yaml(msg.dyaw_rad, out);
    out << "\n";
  }

  // member: max_linear_speed_mps
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "max_linear_speed_mps: ";
    rosidl_generator_traits::value_to_yaml(msg.max_linear_speed_mps, out);
    out << "\n";
  }

  // member: max_angular_speed_rad_s
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "max_angular_speed_rad_s: ";
    rosidl_generator_traits::value_to_yaml(msg.max_angular_speed_rad_s, out);
    out << "\n";
  }

  // member: timeout_ms
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "timeout_ms: ";
    rosidl_generator_traits::value_to_yaml(msg.timeout_ms, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const RelativeMove & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace msg

}  // namespace chassis_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use chassis_interfaces::msg::to_block_style_yaml() instead")]]
inline void to_yaml(
  const chassis_interfaces::msg::RelativeMove & msg,
  std::ostream & out, size_t indentation = 0)
{
  chassis_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use chassis_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const chassis_interfaces::msg::RelativeMove & msg)
{
  return chassis_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<chassis_interfaces::msg::RelativeMove>()
{
  return "chassis_interfaces::msg::RelativeMove";
}

template<>
inline const char * name<chassis_interfaces::msg::RelativeMove>()
{
  return "chassis_interfaces/msg/RelativeMove";
}

template<>
struct has_fixed_size<chassis_interfaces::msg::RelativeMove>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<chassis_interfaces::msg::RelativeMove>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<chassis_interfaces::msg::RelativeMove>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__RELATIVE_MOVE__TRAITS_HPP_

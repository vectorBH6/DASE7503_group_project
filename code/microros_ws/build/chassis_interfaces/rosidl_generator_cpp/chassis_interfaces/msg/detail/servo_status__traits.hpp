// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from chassis_interfaces:msg/ServoStatus.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/servo_status.hpp"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__SERVO_STATUS__TRAITS_HPP_
#define CHASSIS_INTERFACES__MSG__DETAIL__SERVO_STATUS__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "chassis_interfaces/msg/detail/servo_status__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace chassis_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const ServoStatus & msg,
  std::ostream & out)
{
  out << "{";
  // member: request_id
  {
    out << "request_id: ";
    rosidl_generator_traits::value_to_yaml(msg.request_id, out);
    out << ", ";
  }

  // member: servo_id
  {
    out << "servo_id: ";
    rosidl_generator_traits::value_to_yaml(msg.servo_id, out);
    out << ", ";
  }

  // member: angle_deg
  {
    out << "angle_deg: ";
    rosidl_generator_traits::value_to_yaml(msg.angle_deg, out);
    out << ", ";
  }

  // member: pulse_us
  {
    out << "pulse_us: ";
    rosidl_generator_traits::value_to_yaml(msg.pulse_us, out);
    out << ", ";
  }

  // member: accepted
  {
    out << "accepted: ";
    rosidl_generator_traits::value_to_yaml(msg.accepted, out);
    out << ", ";
  }

  // member: error_code
  {
    out << "error_code: ";
    rosidl_generator_traits::value_to_yaml(msg.error_code, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ServoStatus & msg,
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

  // member: servo_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "servo_id: ";
    rosidl_generator_traits::value_to_yaml(msg.servo_id, out);
    out << "\n";
  }

  // member: angle_deg
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "angle_deg: ";
    rosidl_generator_traits::value_to_yaml(msg.angle_deg, out);
    out << "\n";
  }

  // member: pulse_us
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "pulse_us: ";
    rosidl_generator_traits::value_to_yaml(msg.pulse_us, out);
    out << "\n";
  }

  // member: accepted
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "accepted: ";
    rosidl_generator_traits::value_to_yaml(msg.accepted, out);
    out << "\n";
  }

  // member: error_code
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "error_code: ";
    rosidl_generator_traits::value_to_yaml(msg.error_code, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ServoStatus & msg, bool use_flow_style = false)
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
  const chassis_interfaces::msg::ServoStatus & msg,
  std::ostream & out, size_t indentation = 0)
{
  chassis_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use chassis_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const chassis_interfaces::msg::ServoStatus & msg)
{
  return chassis_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<chassis_interfaces::msg::ServoStatus>()
{
  return "chassis_interfaces::msg::ServoStatus";
}

template<>
inline const char * name<chassis_interfaces::msg::ServoStatus>()
{
  return "chassis_interfaces/msg/ServoStatus";
}

template<>
struct has_fixed_size<chassis_interfaces::msg::ServoStatus>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<chassis_interfaces::msg::ServoStatus>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<chassis_interfaces::msg::ServoStatus>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__SERVO_STATUS__TRAITS_HPP_

// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from chassis_interfaces:msg/ChassisStatus.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "chassis_interfaces/msg/chassis_status.hpp"


#ifndef CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__TRAITS_HPP_
#define CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "chassis_interfaces/msg/detail/chassis_status__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace chassis_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const ChassisStatus & msg,
  std::ostream & out)
{
  out << "{";
  // member: last_command_id
  {
    out << "last_command_id: ";
    rosidl_generator_traits::value_to_yaml(msg.last_command_id, out);
    out << ", ";
  }

  // member: last_command_result
  {
    out << "last_command_result: ";
    rosidl_generator_traits::value_to_yaml(msg.last_command_result, out);
    out << ", ";
  }

  // member: last_command_error
  {
    out << "last_command_error: ";
    rosidl_generator_traits::value_to_yaml(msg.last_command_error, out);
    out << ", ";
  }

  // member: action_id
  {
    out << "action_id: ";
    rosidl_generator_traits::value_to_yaml(msg.action_id, out);
    out << ", ";
  }

  // member: action_state
  {
    out << "action_state: ";
    rosidl_generator_traits::value_to_yaml(msg.action_state, out);
    out << ", ";
  }

  // member: fault
  {
    out << "fault: ";
    rosidl_generator_traits::value_to_yaml(msg.fault, out);
    out << ", ";
  }

  // member: emergency_stopped
  {
    out << "emergency_stopped: ";
    rosidl_generator_traits::value_to_yaml(msg.emergency_stopped, out);
    out << ", ";
  }

  // member: remaining_x_m
  {
    out << "remaining_x_m: ";
    rosidl_generator_traits::value_to_yaml(msg.remaining_x_m, out);
    out << ", ";
  }

  // member: remaining_y_m
  {
    out << "remaining_y_m: ";
    rosidl_generator_traits::value_to_yaml(msg.remaining_y_m, out);
    out << ", ";
  }

  // member: remaining_yaw_rad
  {
    out << "remaining_yaw_rad: ";
    rosidl_generator_traits::value_to_yaml(msg.remaining_yaw_rad, out);
    out << ", ";
  }

  // member: x_m
  {
    out << "x_m: ";
    rosidl_generator_traits::value_to_yaml(msg.x_m, out);
    out << ", ";
  }

  // member: y_m
  {
    out << "y_m: ";
    rosidl_generator_traits::value_to_yaml(msg.y_m, out);
    out << ", ";
  }

  // member: yaw_rad
  {
    out << "yaw_rad: ";
    rosidl_generator_traits::value_to_yaml(msg.yaw_rad, out);
    out << ", ";
  }

  // member: vx_mps
  {
    out << "vx_mps: ";
    rosidl_generator_traits::value_to_yaml(msg.vx_mps, out);
    out << ", ";
  }

  // member: vy_mps
  {
    out << "vy_mps: ";
    rosidl_generator_traits::value_to_yaml(msg.vy_mps, out);
    out << ", ";
  }

  // member: wz_rad_s
  {
    out << "wz_rad_s: ";
    rosidl_generator_traits::value_to_yaml(msg.wz_rad_s, out);
    out << ", ";
  }

  // member: wheel_target_mps
  {
    if (msg.wheel_target_mps.size() == 0) {
      out << "wheel_target_mps: []";
    } else {
      out << "wheel_target_mps: [";
      size_t pending_items = msg.wheel_target_mps.size();
      for (auto item : msg.wheel_target_mps) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: wheel_measured_mps
  {
    if (msg.wheel_measured_mps.size() == 0) {
      out << "wheel_measured_mps: []";
    } else {
      out << "wheel_measured_mps: [";
      size_t pending_items = msg.wheel_measured_mps.size();
      for (auto item : msg.wheel_measured_mps) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: wheel_duty
  {
    if (msg.wheel_duty.size() == 0) {
      out << "wheel_duty: []";
    } else {
      out << "wheel_duty: [";
      size_t pending_items = msg.wheel_duty.size();
      for (auto item : msg.wheel_duty) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: wheel_encoder_count
  {
    if (msg.wheel_encoder_count.size() == 0) {
      out << "wheel_encoder_count: []";
    } else {
      out << "wheel_encoder_count: [";
      size_t pending_items = msg.wheel_encoder_count.size();
      for (auto item : msg.wheel_encoder_count) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ChassisStatus & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: last_command_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "last_command_id: ";
    rosidl_generator_traits::value_to_yaml(msg.last_command_id, out);
    out << "\n";
  }

  // member: last_command_result
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "last_command_result: ";
    rosidl_generator_traits::value_to_yaml(msg.last_command_result, out);
    out << "\n";
  }

  // member: last_command_error
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "last_command_error: ";
    rosidl_generator_traits::value_to_yaml(msg.last_command_error, out);
    out << "\n";
  }

  // member: action_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "action_id: ";
    rosidl_generator_traits::value_to_yaml(msg.action_id, out);
    out << "\n";
  }

  // member: action_state
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "action_state: ";
    rosidl_generator_traits::value_to_yaml(msg.action_state, out);
    out << "\n";
  }

  // member: fault
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "fault: ";
    rosidl_generator_traits::value_to_yaml(msg.fault, out);
    out << "\n";
  }

  // member: emergency_stopped
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "emergency_stopped: ";
    rosidl_generator_traits::value_to_yaml(msg.emergency_stopped, out);
    out << "\n";
  }

  // member: remaining_x_m
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "remaining_x_m: ";
    rosidl_generator_traits::value_to_yaml(msg.remaining_x_m, out);
    out << "\n";
  }

  // member: remaining_y_m
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "remaining_y_m: ";
    rosidl_generator_traits::value_to_yaml(msg.remaining_y_m, out);
    out << "\n";
  }

  // member: remaining_yaw_rad
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "remaining_yaw_rad: ";
    rosidl_generator_traits::value_to_yaml(msg.remaining_yaw_rad, out);
    out << "\n";
  }

  // member: x_m
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "x_m: ";
    rosidl_generator_traits::value_to_yaml(msg.x_m, out);
    out << "\n";
  }

  // member: y_m
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "y_m: ";
    rosidl_generator_traits::value_to_yaml(msg.y_m, out);
    out << "\n";
  }

  // member: yaw_rad
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "yaw_rad: ";
    rosidl_generator_traits::value_to_yaml(msg.yaw_rad, out);
    out << "\n";
  }

  // member: vx_mps
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "vx_mps: ";
    rosidl_generator_traits::value_to_yaml(msg.vx_mps, out);
    out << "\n";
  }

  // member: vy_mps
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "vy_mps: ";
    rosidl_generator_traits::value_to_yaml(msg.vy_mps, out);
    out << "\n";
  }

  // member: wz_rad_s
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "wz_rad_s: ";
    rosidl_generator_traits::value_to_yaml(msg.wz_rad_s, out);
    out << "\n";
  }

  // member: wheel_target_mps
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.wheel_target_mps.size() == 0) {
      out << "wheel_target_mps: []\n";
    } else {
      out << "wheel_target_mps:\n";
      for (auto item : msg.wheel_target_mps) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: wheel_measured_mps
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.wheel_measured_mps.size() == 0) {
      out << "wheel_measured_mps: []\n";
    } else {
      out << "wheel_measured_mps:\n";
      for (auto item : msg.wheel_measured_mps) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: wheel_duty
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.wheel_duty.size() == 0) {
      out << "wheel_duty: []\n";
    } else {
      out << "wheel_duty:\n";
      for (auto item : msg.wheel_duty) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: wheel_encoder_count
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.wheel_encoder_count.size() == 0) {
      out << "wheel_encoder_count: []\n";
    } else {
      out << "wheel_encoder_count:\n";
      for (auto item : msg.wheel_encoder_count) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ChassisStatus & msg, bool use_flow_style = false)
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
  const chassis_interfaces::msg::ChassisStatus & msg,
  std::ostream & out, size_t indentation = 0)
{
  chassis_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use chassis_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const chassis_interfaces::msg::ChassisStatus & msg)
{
  return chassis_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<chassis_interfaces::msg::ChassisStatus>()
{
  return "chassis_interfaces::msg::ChassisStatus";
}

template<>
inline const char * name<chassis_interfaces::msg::ChassisStatus>()
{
  return "chassis_interfaces/msg/ChassisStatus";
}

template<>
struct has_fixed_size<chassis_interfaces::msg::ChassisStatus>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<chassis_interfaces::msg::ChassisStatus>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<chassis_interfaces::msg::ChassisStatus>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // CHASSIS_INTERFACES__MSG__DETAIL__CHASSIS_STATUS__TRAITS_HPP_

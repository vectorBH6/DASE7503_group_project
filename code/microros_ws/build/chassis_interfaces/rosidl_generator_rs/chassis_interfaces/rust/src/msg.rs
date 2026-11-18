#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};



// Corresponds to chassis_interfaces__msg__RelativeMove
/// One non-blocking relative pose command in the chassis frame at start.
/// Positive X forward, positive Y left, positive yaw counter-clockwise.
/// The sender must use nonzero, increasing request_id values after each ESP boot.

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct RelativeMove {

    // This member is not documented.
    #[allow(missing_docs)]
    pub request_id: u32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub dx_m: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub dy_m: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub dyaw_rad: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub max_linear_speed_mps: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub max_angular_speed_rad_s: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub timeout_ms: u32,

}



impl Default for RelativeMove {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::RelativeMove::default())
  }
}

impl rosidl_runtime_rs::Message for RelativeMove {
  type RmwMsg = super::msg::rmw::RelativeMove;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        request_id: msg.request_id,
        dx_m: msg.dx_m,
        dy_m: msg.dy_m,
        dyaw_rad: msg.dyaw_rad,
        max_linear_speed_mps: msg.max_linear_speed_mps,
        max_angular_speed_rad_s: msg.max_angular_speed_rad_s,
        timeout_ms: msg.timeout_ms,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      request_id: msg.request_id,
      dx_m: msg.dx_m,
      dy_m: msg.dy_m,
      dyaw_rad: msg.dyaw_rad,
      max_linear_speed_mps: msg.max_linear_speed_mps,
      max_angular_speed_rad_s: msg.max_angular_speed_rad_s,
      timeout_ms: msg.timeout_ms,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      request_id: msg.request_id,
      dx_m: msg.dx_m,
      dy_m: msg.dy_m,
      dyaw_rad: msg.dyaw_rad,
      max_linear_speed_mps: msg.max_linear_speed_mps,
      max_angular_speed_rad_s: msg.max_angular_speed_rad_s,
      timeout_ms: msg.timeout_ms,
    }
  }
}


// Corresponds to chassis_interfaces__msg__ChassisStatus

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ChassisStatus {
    /// Last received relative-move request and its admission result.
    pub last_command_id: u32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub last_command_result: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub last_command_error: i32,

    /// Last accepted action and its current or terminal result.
    pub action_id: u32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub action_state: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fault: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub emergency_stopped: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub remaining_x_m: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub remaining_y_m: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub remaining_yaw_rad: f32,

    /// Encoder-derived pose and body velocity; yaw is unwrapped.
    pub x_m: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub y_m: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub yaw_rad: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub vx_mps: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub vy_mps: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub wz_rad_s: f32,

    /// M1 front-left, M2 rear-left, M3 front-right, M4 rear-right.
    pub wheel_target_mps: [f32; 4],


    // This member is not documented.
    #[allow(missing_docs)]
    pub wheel_measured_mps: [f32; 4],


    // This member is not documented.
    #[allow(missing_docs)]
    pub wheel_duty: [f32; 4],


    // This member is not documented.
    #[allow(missing_docs)]
    pub wheel_encoder_count: [i32; 4],

}

impl ChassisStatus {

    // This constant is not documented.
    #[allow(missing_docs)]
    pub const COMMAND_NONE: u8 = 0;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const COMMAND_ACCEPTED: u8 = 1;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const COMMAND_REJECTED: u8 = 2;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ACTION_IDLE: u8 = 0;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ACTION_RUNNING: u8 = 1;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ACTION_SUCCEEDED: u8 = 2;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ACTION_CANCELLED: u8 = 3;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ACTION_TIMED_OUT: u8 = 4;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const ACTION_FAULT: u8 = 5;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const FAULT_NONE: u8 = 0;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const FAULT_ENCODER_READ: u8 = 1;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const FAULT_MOTOR_OUTPUT: u8 = 2;

}


impl Default for ChassisStatus {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::ChassisStatus::default())
  }
}

impl rosidl_runtime_rs::Message for ChassisStatus {
  type RmwMsg = super::msg::rmw::ChassisStatus;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        last_command_id: msg.last_command_id,
        last_command_result: msg.last_command_result,
        last_command_error: msg.last_command_error,
        action_id: msg.action_id,
        action_state: msg.action_state,
        fault: msg.fault,
        emergency_stopped: msg.emergency_stopped,
        remaining_x_m: msg.remaining_x_m,
        remaining_y_m: msg.remaining_y_m,
        remaining_yaw_rad: msg.remaining_yaw_rad,
        x_m: msg.x_m,
        y_m: msg.y_m,
        yaw_rad: msg.yaw_rad,
        vx_mps: msg.vx_mps,
        vy_mps: msg.vy_mps,
        wz_rad_s: msg.wz_rad_s,
        wheel_target_mps: msg.wheel_target_mps,
        wheel_measured_mps: msg.wheel_measured_mps,
        wheel_duty: msg.wheel_duty,
        wheel_encoder_count: msg.wheel_encoder_count,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      last_command_id: msg.last_command_id,
      last_command_result: msg.last_command_result,
      last_command_error: msg.last_command_error,
      action_id: msg.action_id,
      action_state: msg.action_state,
      fault: msg.fault,
      emergency_stopped: msg.emergency_stopped,
      remaining_x_m: msg.remaining_x_m,
      remaining_y_m: msg.remaining_y_m,
      remaining_yaw_rad: msg.remaining_yaw_rad,
      x_m: msg.x_m,
      y_m: msg.y_m,
      yaw_rad: msg.yaw_rad,
      vx_mps: msg.vx_mps,
      vy_mps: msg.vy_mps,
      wz_rad_s: msg.wz_rad_s,
        wheel_target_mps: msg.wheel_target_mps,
        wheel_measured_mps: msg.wheel_measured_mps,
        wheel_duty: msg.wheel_duty,
        wheel_encoder_count: msg.wheel_encoder_count,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      last_command_id: msg.last_command_id,
      last_command_result: msg.last_command_result,
      last_command_error: msg.last_command_error,
      action_id: msg.action_id,
      action_state: msg.action_state,
      fault: msg.fault,
      emergency_stopped: msg.emergency_stopped,
      remaining_x_m: msg.remaining_x_m,
      remaining_y_m: msg.remaining_y_m,
      remaining_yaw_rad: msg.remaining_yaw_rad,
      x_m: msg.x_m,
      y_m: msg.y_m,
      yaw_rad: msg.yaw_rad,
      vx_mps: msg.vx_mps,
      vy_mps: msg.vy_mps,
      wz_rad_s: msg.wz_rad_s,
      wheel_target_mps: msg.wheel_target_mps,
      wheel_measured_mps: msg.wheel_measured_mps,
      wheel_duty: msg.wheel_duty,
      wheel_encoder_count: msg.wheel_encoder_count,
    }
  }
}


// Corresponds to chassis_interfaces__msg__ServoCommand
/// Servo IDs: 1=S1 GPIO8, 2=S2. MG996R calibrated 0..180 degrees.

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ServoCommand {

    // This member is not documented.
    #[allow(missing_docs)]
    pub request_id: u32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub servo_id: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub angle_deg: u16,

    /// Maximum commanded speed; valid range 1..180 deg/s.
    pub speed_deg_s: f32,

}



impl Default for ServoCommand {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::ServoCommand::default())
  }
}

impl rosidl_runtime_rs::Message for ServoCommand {
  type RmwMsg = super::msg::rmw::ServoCommand;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        request_id: msg.request_id,
        servo_id: msg.servo_id,
        angle_deg: msg.angle_deg,
        speed_deg_s: msg.speed_deg_s,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      request_id: msg.request_id,
      servo_id: msg.servo_id,
      angle_deg: msg.angle_deg,
      speed_deg_s: msg.speed_deg_s,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      request_id: msg.request_id,
      servo_id: msg.servo_id,
      angle_deg: msg.angle_deg,
      speed_deg_s: msg.speed_deg_s,
    }
  }
}


// Corresponds to chassis_interfaces__msg__ServoStatus

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ServoStatus {

    // This member is not documented.
    #[allow(missing_docs)]
    pub request_id: u32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub servo_id: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub angle_deg: u16,


    // This member is not documented.
    #[allow(missing_docs)]
    pub pulse_us: u32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub accepted: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub error_code: i32,

}



impl Default for ServoStatus {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::ServoStatus::default())
  }
}

impl rosidl_runtime_rs::Message for ServoStatus {
  type RmwMsg = super::msg::rmw::ServoStatus;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        request_id: msg.request_id,
        servo_id: msg.servo_id,
        angle_deg: msg.angle_deg,
        pulse_us: msg.pulse_us,
        accepted: msg.accepted,
        error_code: msg.error_code,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      request_id: msg.request_id,
      servo_id: msg.servo_id,
      angle_deg: msg.angle_deg,
      pulse_us: msg.pulse_us,
      accepted: msg.accepted,
      error_code: msg.error_code,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      request_id: msg.request_id,
      servo_id: msg.servo_id,
      angle_deg: msg.angle_deg,
      pulse_us: msg.pulse_us,
      accepted: msg.accepted,
      error_code: msg.error_code,
    }
  }
}



#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};


#[link(name = "chassis_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__chassis_interfaces__msg__RelativeMove() -> *const std::ffi::c_void;
}

#[link(name = "chassis_interfaces__rosidl_generator_c")]
extern "C" {
    fn chassis_interfaces__msg__RelativeMove__init(msg: *mut RelativeMove) -> bool;
    fn chassis_interfaces__msg__RelativeMove__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<RelativeMove>, size: usize) -> bool;
    fn chassis_interfaces__msg__RelativeMove__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<RelativeMove>);
    fn chassis_interfaces__msg__RelativeMove__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<RelativeMove>, out_seq: *mut rosidl_runtime_rs::Sequence<RelativeMove>) -> bool;
}

// Corresponds to chassis_interfaces__msg__RelativeMove
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]

/// One non-blocking relative pose command in the chassis frame at start.
/// Positive X forward, positive Y left, positive yaw counter-clockwise.
/// The sender must use nonzero, increasing request_id values after each ESP boot.

#[repr(C)]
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
    unsafe {
      let mut msg = std::mem::zeroed();
      if !chassis_interfaces__msg__RelativeMove__init(&mut msg as *mut _) {
        panic!("Call to chassis_interfaces__msg__RelativeMove__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for RelativeMove {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__RelativeMove__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__RelativeMove__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__RelativeMove__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for RelativeMove {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for RelativeMove where Self: Sized {
  const TYPE_NAME: &'static str = "chassis_interfaces/msg/RelativeMove";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__chassis_interfaces__msg__RelativeMove() }
  }
}


#[link(name = "chassis_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__chassis_interfaces__msg__ChassisStatus() -> *const std::ffi::c_void;
}

#[link(name = "chassis_interfaces__rosidl_generator_c")]
extern "C" {
    fn chassis_interfaces__msg__ChassisStatus__init(msg: *mut ChassisStatus) -> bool;
    fn chassis_interfaces__msg__ChassisStatus__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ChassisStatus>, size: usize) -> bool;
    fn chassis_interfaces__msg__ChassisStatus__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ChassisStatus>);
    fn chassis_interfaces__msg__ChassisStatus__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ChassisStatus>, out_seq: *mut rosidl_runtime_rs::Sequence<ChassisStatus>) -> bool;
}

// Corresponds to chassis_interfaces__msg__ChassisStatus
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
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
    unsafe {
      let mut msg = std::mem::zeroed();
      if !chassis_interfaces__msg__ChassisStatus__init(&mut msg as *mut _) {
        panic!("Call to chassis_interfaces__msg__ChassisStatus__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ChassisStatus {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__ChassisStatus__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__ChassisStatus__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__ChassisStatus__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ChassisStatus {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ChassisStatus where Self: Sized {
  const TYPE_NAME: &'static str = "chassis_interfaces/msg/ChassisStatus";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__chassis_interfaces__msg__ChassisStatus() }
  }
}


#[link(name = "chassis_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__chassis_interfaces__msg__ServoCommand() -> *const std::ffi::c_void;
}

#[link(name = "chassis_interfaces__rosidl_generator_c")]
extern "C" {
    fn chassis_interfaces__msg__ServoCommand__init(msg: *mut ServoCommand) -> bool;
    fn chassis_interfaces__msg__ServoCommand__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ServoCommand>, size: usize) -> bool;
    fn chassis_interfaces__msg__ServoCommand__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ServoCommand>);
    fn chassis_interfaces__msg__ServoCommand__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ServoCommand>, out_seq: *mut rosidl_runtime_rs::Sequence<ServoCommand>) -> bool;
}

// Corresponds to chassis_interfaces__msg__ServoCommand
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]

/// Servo IDs: 1=S1 GPIO8, 2=S2. MG996R calibrated 0..180 degrees.

#[repr(C)]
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
    unsafe {
      let mut msg = std::mem::zeroed();
      if !chassis_interfaces__msg__ServoCommand__init(&mut msg as *mut _) {
        panic!("Call to chassis_interfaces__msg__ServoCommand__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ServoCommand {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__ServoCommand__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__ServoCommand__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__ServoCommand__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ServoCommand {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ServoCommand where Self: Sized {
  const TYPE_NAME: &'static str = "chassis_interfaces/msg/ServoCommand";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__chassis_interfaces__msg__ServoCommand() }
  }
}


#[link(name = "chassis_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__chassis_interfaces__msg__ServoStatus() -> *const std::ffi::c_void;
}

#[link(name = "chassis_interfaces__rosidl_generator_c")]
extern "C" {
    fn chassis_interfaces__msg__ServoStatus__init(msg: *mut ServoStatus) -> bool;
    fn chassis_interfaces__msg__ServoStatus__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ServoStatus>, size: usize) -> bool;
    fn chassis_interfaces__msg__ServoStatus__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ServoStatus>);
    fn chassis_interfaces__msg__ServoStatus__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ServoStatus>, out_seq: *mut rosidl_runtime_rs::Sequence<ServoStatus>) -> bool;
}

// Corresponds to chassis_interfaces__msg__ServoStatus
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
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
    unsafe {
      let mut msg = std::mem::zeroed();
      if !chassis_interfaces__msg__ServoStatus__init(&mut msg as *mut _) {
        panic!("Call to chassis_interfaces__msg__ServoStatus__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ServoStatus {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__ServoStatus__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__ServoStatus__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { chassis_interfaces__msg__ServoStatus__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ServoStatus {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ServoStatus where Self: Sized {
  const TYPE_NAME: &'static str = "chassis_interfaces/msg/ServoStatus";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__chassis_interfaces__msg__ServoStatus() }
  }
}



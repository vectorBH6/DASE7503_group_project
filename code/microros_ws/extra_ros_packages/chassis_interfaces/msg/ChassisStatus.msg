uint8 COMMAND_NONE=0
uint8 COMMAND_ACCEPTED=1
uint8 COMMAND_REJECTED=2

uint8 ACTION_IDLE=0
uint8 ACTION_RUNNING=1
uint8 ACTION_SUCCEEDED=2
uint8 ACTION_CANCELLED=3
uint8 ACTION_TIMED_OUT=4
uint8 ACTION_FAULT=5

uint8 FAULT_NONE=0
uint8 FAULT_ENCODER_READ=1
uint8 FAULT_MOTOR_OUTPUT=2

# Last received relative-move request and its admission result.
uint32 last_command_id
uint8 last_command_result
int32 last_command_error

# Last accepted action and its current or terminal result.
uint32 action_id
uint8 action_state
uint8 fault
bool emergency_stopped
float32 remaining_x_m
float32 remaining_y_m
float32 remaining_yaw_rad

# Wheel-derived translation; unwrapped yaw and yaw rate use gyro during assisted translation.
float64 x_m
float64 y_m
float64 yaw_rad
float32 vx_mps
float32 vy_mps
float32 wz_rad_s

# M1 front-left, M2 rear-left, M3 front-right, M4 rear-right.
float32[4] wheel_target_mps
float32[4] wheel_measured_mps
float32[4] wheel_duty
int32[4] wheel_encoder_count

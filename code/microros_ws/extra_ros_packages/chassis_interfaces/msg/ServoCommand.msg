# Servo IDs: 1=S1 GPIO8, 2=S2. MG996R calibrated 0..180 degrees.
uint32 request_id
uint8 servo_id
uint16 angle_deg
float32 speed_deg_s # 0: direct angle set; 1..180 deg/s: interpolated maximum speed.

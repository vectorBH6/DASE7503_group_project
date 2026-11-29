# YB-ECT01-V2.0 pin allocation

This table is transcribed from the assignment material. The C definitions in
`components/board_config/include/board_pins.h` are authoritative for firmware.

| Function | Signal | GPIO |
|---|---|---:|
| Motor M1 | PWM A / B | 4 / 5 |
| Motor M1 | Encoder A / B | 6 / 7 |
| Motor M2 | PWM A / B | 15 / 16 |
| Motor M2 | Encoder A / B | 47 / 48 |
| Motor M3 | PWM A / B | 9 / 10 |
| Motor M3 | Encoder A / B | 11 / 12 |
| Motor M4 | PWM A / B | 13 / 14 |
| Motor M4 | Encoder A / B | 1 / 2 |
| Servo | S1 / S2 | 8 / 21 |
| IMU (ICM-42670-P) | SCL / SDA / INT | 39 / 40 / 41 |
| Type-C UART0 | TX / RX | 43 / 44 |
| Sensor UART | RX / TX | 17 / 18 |
| Battery monitor | ADC | 3 |
| Status LED | output | 45 |
| Buzzer | output | 46 |
| User key | input | 42 |
| Boot key | input | 0 |
| Expansion | GPIO | 35 / 36 |

The chassis wiring is M1 rear left, M2 rear right, M3 front left and M4 front right.
Signal polarity, encoder counts per revolution and battery divider ratio still
require V2.0 hardware verification. Verify the IMU identity
at runtime using WHO_AM_I (`0x67`) before treating it as confirmed on this unit.


# ESP32 驱动与 C 接口

硬件驱动对外提供 `include/` 下的函数，调用方检查 `esp_err_t`。GPIO 统一取自 [board_pins.h](../components/board_config/include/board_pins.h)。组件接收本地数值，ROS 消息的解包在正式应用中完成。

| 组件 | 接口与单位 |
|---|---|
| `pwm_motor` | LEDC 以 25 kHz、10 位精度驱动 H 桥。`pwm_motor_set_input_duty_permille()` 接受 0～1000，切换 A/B 输入时先将相反输入清零。上电占空比为零。 |
| `encoder` | PCNT 对 AB 两相双边沿计数，毛刺滤波为 1000 ns。`encoder_get_count()` / `encoder_get_counts()` 读取原始累计值，`encoder_clear()` / `encoder_clear_all()` 清零。 |
| `chassis_control` | `chassis_set_velocity(vx, vy, wz)` 使用 m/s 和 rad/s。`chassis_move_relative()` 以 m、rad 为单位启动异步动作；名称含 `_cm`、`_deg` 的封装使用厘米和度。`chassis_get_wheel_states()` 可读四轮的目标、实测速度、带符号的 PWM 和编码器计数。 |
| `servo` | S1/S2 使用 50 Hz MCPWM。`servo_set_angle_deg()` 和 `servo_set_pulse_us()` 直接设置目标并取消插值。`servo_move_smooth_deg_at_speed()` 以 1～180 °/s 为上限、180 °/s² 加减速；`servo_move_smooth_deg()` 默认 90 °/s。 |
| `imu` | `imu_init()` 识别 ICM-42670-P，`imu_read()` 返回原始读数、g 和 °/s。量程 ±4 g、±2000 °/s，芯片输出 400 Hz。正式固件用 `imu_heading_start()` 启动独立采样与静止标定，`imu_heading_read()` 提供相对航向（rad）、角速度（rad/s）及采样连续性编号。 |
| `microros_bridge` | `microros_bridge_init_serial_transport()` 配置 UART0 的 micro-ROS 自定义传输，115200 baud、8-N-1。应用通过组件清单引入 micro-ROS ESP-IDF 24.x。 |

## 轮序与标定

以车辆前进方向为准，M1 接左后轮，M2 接右后轮，M3 接左前轮，M4 接右前轮。按 M1～M4 排列，固件默认电机极性为 `[-1,+1,-1,+1]`，编码器极性为 `[+1,-1,+1,-1]`。

新版底盘图标注的轮心距为前后 174 mm（车体 X 轴）、左右 196 mm（车体 Y 轴）。麦克纳姆轮运动学使用两者的半和 0.185 m 计算转向。轮径标称 65 mm。雅博 310 电机按 13 线、1:20 减速、四倍频计数得到 1040 次/轮转。横移打滑和有效轮径影响定距精度。[雅博编码器说明](https://www.yahboom.net/public/upload/upload-html/1708418518/Read%20motor%20encoder%20data.html)

## 异步动作示例

`chassis_set_velocity()` 的默认平移合速度上限为 1.0 m/s，角速度范围为 −3.14～+3.14 rad/s。`chassis_move_relative()` 的两个速度上限都须为正数，超过上述上限时按固件配置限幅。

在默认轮心距下，以 1.0 m/s 沿 45° 方向平移并同时以 3.14 rad/s 转向，最快的轮子需要约 1.9951 m/s 的轮缘线速度。固件据此设置单轮目标上限。实车可以达到的速度仍待测量。

```c
ESP_ERROR_CHECK(chassis_control_init(NULL));

/* Travel 40 cm forward at 8 cm/s; action runs asynchronously. */
ESP_ERROR_CHECK(chassis_forward_cm(40.0f, 8.0f, 10000));
chassis_action_status_t status;
do {
    ESP_ERROR_CHECK(chassis_get_action_status(&status));
    vTaskDelay(pdMS_TO_TICKS(50));
} while (status.state == CHASSIS_ACTION_RUNNING);

/* Rotate clockwise 90 degrees at 30 degrees/s. */
ESP_ERROR_CHECK(chassis_rotate_deg(-90.0f, 30.0f, 8000));
```

继续查询返回状态才能区分成功、取消、超时和故障。定距动作进行中，速度接口返回 `ESP_ERR_INVALID_STATE`。用 `chassis_cancel_action()` 或 `chassis_stop()` 结束动作后再切换控制方式。终态保留至下一次定距动作。连续速度需定期刷新，500 ms 无新指令时底盘减速停止。

## 停止与保持

- 在任务上下文调用 `chassis_emergency_stop()`。该调用与控制周期的 PWM 写入串行化，成功后急停锁存。`chassis_get_safety_status()` 区分手动急停和编码器／电机输出故障。`chassis_clear_emergency_stop()` 仅解除手动急停；发生硬件故障须排查并重启。若驱动停止 PWM 失败，应切断电机电源。
- 底盘在反馈明显反向时切断该轮 PWM，超速保护阈值同时考虑 15 cm/s 和两倍轮速目标。更换电机、轮径或减速比后先架空核对极性，再实测标定。
- 舵机上电保持引脚低电平。首次插值从假设的 1500 μs 中位起步，须留足机构行程。S1 上的 MG996R 已验证 0～180° 对应 500～2500 μs；S2 沿用映射，需单独校准。`servo_get_pulse_us()` 与 `servo_get_target_pulse_us()` 分别读取当前指令和目标脉宽。`servo_hold_all()` 保持当前 PWM，`servo_disable()` / `servo_disable_all()` 关闭输出。

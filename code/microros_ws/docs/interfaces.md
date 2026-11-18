# ESP32 ROS 接口

本页供树莓派上的控制、导航和任务节点参考。消息源位于 [extra_ros_packages/chassis_interfaces](../extra_ros_packages/chassis_interfaces/)，控制示例见 [esp32_control.py](../exmaple/esp32_control.py)。

## Topic

方向以 ESP32 为准。坐标为 `+X` 向前、`+Y` 向左、`+yaw` 逆时针；ROS 消息使用米、弧度和秒，CLI 示例会转换 mm、cm/s、度等输入单位。

| 方向 | Topic | 类型 | 用途 |
|---|---|---|---|
| 订阅 | `/cmd_vel` | `geometry_msgs/msg/Twist` | `linear.x / linear.y / angular.z` 连续速度 |
| 订阅 | `/chassis/move` | `chassis_interfaces/msg/RelativeMove` | 相对距离与旋转动作 |
| 发布 | `/chassis/status` | `chassis_interfaces/msg/ChassisStatus` | 接收结果、动作状态、故障、编码器里程计与逐轮状态 |
| 订阅 | `/chassis/cancel` | `std_msgs/msg/UInt32` | 取消与 `data` 请求号匹配的运行中动作 |
| 订阅 | `/chassis/estop` | `std_msgs/msg/Bool` | `true` 锁存软件急停，`false` 请求解除手动急停 |
| 订阅 | `/servo/command` | `chassis_interfaces/msg/ServoCommand` | S1/S2 的目标角度和指令速度 |
| 发布 | `/servo/status` | `chassis_interfaces/msg/ServoStatus` | 舵机目标接收结果 |

## 动作与控制权

- `request_id` 在一次 ESP32 启动期间必须非零递增；重复或旧编号会忽略，多客户端需协调编号。
- `last_command_id/result/error` 表示定距命令的接收结果；`action_id/state` 表示执行结果。只有匹配请求号的 `ACTION_SUCCEEDED` 才代表控制器报告动作成功，另需处理取消、超时和故障。
- 定距动作执行期间，`/cmd_vel` 不会覆盖动作；切换控制方式前先结束或取消动作，并停掉旧速度发布者。
- 连续速度需要持续刷新，500 ms 无新指令会减速停止，同一时刻只保留一个持续速度发布者。
- 状态约 10 Hz、闭环任务 200 Hz、主机示例目标发送频率 100 Hz；这些不是串口保证到达率或延迟。

## 反馈与恢复

- `wheel_*[0..3]` 依次为 M1 左前、M2 左后、M3 右前、M4 右后；里程计来自编码器，未融合 IMU，也没有现成的标准 `/odom` 和 TF 转接节点。
- 舵机编号为 1/2，目标角度 0～180°；`speed_deg_s=0` 直接设置 PWM，1～180 表示插值最大指令速度。`accepted=true` 只代表目标被接受，不证明机械到位。
- 插值模式的首次命令从假定中位开始，没有实际角度反馈，首次动作可能产生跳动；角度和行程需按机构标定。
- `fault` 非零时不能用解除手动急停恢复；先排查故障再重启。Agent 失联或 ROS 出错后，固件急停并停止 ROS 任务，舵机保持最后 PWM；恢复 Agent 后需重启 ESP32。

修改共享消息字段后，ESP32 固件和主机消息包必须同步重新构建。`/chassis/status` 的 `wheel_duty` 为带符号的逻辑占空比，`wheel_encoder_count` 为原始累计数。`/servo/status.pulse_us` 为目标脉宽。

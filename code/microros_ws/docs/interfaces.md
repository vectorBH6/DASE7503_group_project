# ESP32 ROS 接口

本页供树莓派上的控制、导航和任务节点参考。消息源位于 [extra_ros_packages/chassis_interfaces](../extra_ros_packages/chassis_interfaces/)，控制示例见 [esp32_control.py](../exmaple/esp32_control.py)。

## Topic

方向以 ESP32 为准。坐标为 `+X` 向前、`+Y` 向左、`+yaw` 逆时针；ROS 消息使用米、弧度和秒，CLI 示例会转换 mm、cm/s、度等输入单位。

| 方向 | Topic | 类型 | 用途 |
|---|---|---|---|
| 订阅 | `/cmd_vel` | `geometry_msgs/msg/Twist` | `linear.x / linear.y / angular.z` 连续速度 |
| 订阅 | `/chassis/move` | `chassis_interfaces/msg/RelativeMove` | 相对距离与旋转动作 |
| 发布 | `/chassis/status` | `chassis_interfaces/msg/ChassisStatus` | 接收结果、动作状态、故障、底盘里程计与逐轮状态 |
| 订阅 | `/chassis/cancel` | `std_msgs/msg/UInt32` | 取消与 `data` 请求号匹配的运行中动作 |
| 订阅 | `/chassis/estop` | `std_msgs/msg/Bool` | `true` 锁存软件急停，`false` 请求解除手动急停 |
| 订阅 | `/servo/command` | `chassis_interfaces/msg/ServoCommand` | S1/S2 的目标角度和指令速度 |
| 发布 | `/servo/status` | `chassis_interfaces/msg/ServoStatus` | 舵机目标接收结果 |

`/cmd_vel` 的平移合速度范围为 0～1.0 m/s（0～100 cm/s）。当 `hypot(linear.x, linear.y)` 超过 1.0 m/s 时，固件按同一比例缩小两个分量，保留运动方向。`angular.z` 的范围为 −3.14～+3.14 rad/s，正值表示逆时针转向。定距和定角命令使用正的速度上限，由位移和转角的符号指定方向。

## IMU 航向校正服务

`/chassis/imu_heading` 使用 `std_srvs/srv/SetBool`。发送 `data: true` 开启，`data: false` 关闭。以回复中的 `success` 判断是否成功，`message` 说明原因。上电默认关闭。首次开启前先停车，并让板卡在平地上静止约 2 秒完成标定。

```bash
ros2 service call /chassis/imu_heading std_srvs/srv/SetBool '{data: true}'
```

开启后，`/chassis/move` 使用段首陀螺仪读数作基准。纯平移保持段首方向，原地转向和移动掉头按指定相对转角闭环，转向到位的角差阈值为 1°。`/cmd_vel` 的纯平移会保持航向，同向速度刷新沿用本段基准，零速度、换向、主动转弯或速度指令超时会结束本段。如果有效 IMU 数据在校正中断开，固件会停车，定距动作报告 `ACTION_FAULT`。也可发 `data: false` 恢复编码器控制。

### 在树莓派上检查纠偏方向

运行定距命令或键盘遥控时，在另一个已加载工作区的终端被动监看 `/chassis/status`，按 Ctrl+C 退出。

```bash
python3 exmaple/esp32_control.py imu watch
```

`里程计航向` 是累计航向。定距命令另会显示 `航向误差(目标−估计)`。从上方看，逆时针为正。若车头偏左 10°，保持本段方向所需的误差应约为 −10°。纠偏起效时，`目标轮速差(右−左)` 应转为负值，即右侧两轮的平均目标速度低于左侧两轮；松开车身后，可观察实际角速度是否转为负值，以及角度是否回落。偏右时各符号相反。轮速差已经过控制器的加速度限幅，两侧实际轮速可在定距命令的逐轮输出中对照。

可以先停车检查 IMU 本身。静止标定并执行 `python3 exmaple/esp32_control.py imu on`，记下回执中的 `epoch` 和 `gyro_yaw_deg`。手动将车身逆时针转约 15°，停稳后再执行一次。同一 `epoch` 下，两次 `gyro_yaw_deg` 之差应约为 +15°。`nan` 表示此刻没有有效航向，`epoch` 变化表示两次读数分属两段采样，需重新取初值。

已开启校正时，可在平移过程中再次执行 `imu on` 读取回执，保留本段基准。`active=1` 表示这一段正在用 IMU 纠偏。`deviation_deg` 是相对段首的实测偏角，`correction_deg_s` 是纠偏角速度目标。偏左时前者应为正，后者应为负。`imu watch` 只订阅现有状态话题，关闭 IMU 后显示的是编码器里程计。

## 动作与控制权

- `request_id` 在一次 ESP32 启动期间必须非零递增；重复或旧编号会忽略，多客户端需协调编号。
- `last_command_id/result/error` 表示定距命令的接收结果；`action_id/state` 表示执行结果。只有匹配请求号的 `ACTION_SUCCEEDED` 才代表控制器报告动作成功，另需处理取消、超时和故障。
- 定距动作执行期间，`/cmd_vel` 不会覆盖动作；切换控制方式前先结束或取消动作，并停掉旧速度发布者。
- 连续速度需要持续刷新，500 ms 无新指令会减速停止，同一时刻只保留一个持续速度发布者。
- 状态约 10 Hz，闭环任务为 200 Hz。键盘遥控在行驶时以 100 Hz 刷新速度。启动和停车时各发一小组零速度，随后静止期间让出串口带宽，供舵机等指令使用。

## 反馈与恢复

- `wheel_*[0..3]` 依次为 M1 左后、M2 右后、M3 左前、M4 右前。平移由轮编码器估算。航向校正生效期间，`yaw_rad` 在段首里程计航向上叠加陀螺仪测得的相对转角，`wz_rad_s` 为陀螺仪角速度，该航向用于把平移量转换为 `x_m/y_m`。其他时段由编码器推算转角。需要标准 `/odom` 或 TF 的节点可从这些状态字段转换。
- 舵机编号为 1/2，目标角度 0～180°；`speed_deg_s=0` 直接设置 PWM，1～180 表示插值最大指令速度。`accepted=true` 只代表目标被接受，不证明机械到位。
- 插值模式的首次命令从假定中位开始，没有实际角度反馈，首次动作可能产生跳动；角度和行程需按机构标定。
- `fault` 非零时不能用解除手动急停恢复；先排查故障再重启。Agent 失联或 ROS 出错后，固件急停并停止 ROS 任务，舵机保持最后 PWM；恢复 Agent 后需重启 ESP32。

修改共享消息字段后，ESP32 固件和主机消息包必须同步重新构建。`/chassis/status` 的 `wheel_duty` 为带符号的逻辑占空比，`wheel_encoder_count` 为原始累计数。`/servo/status.pulse_us` 为目标脉宽。

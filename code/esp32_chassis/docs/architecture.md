# 正式固件架构

[ros_firmware/main/app_main.c](../ros_firmware/main/app_main.c) 创建 micro-ROS 节点并把指令交给底盘和舵机组件。开发板为 ESP32-S3 rev v0.2，4 MB Flash，2 MB Quad PSRAM。裸机调试入口在 `main/`，正式节点在 `ros_firmware/main/`。

| 执行位置 | 工作 |
|---|---|
| micro-ROS 任务 | 通过 `microros_bridge` 在 UART0 收发 XRCE-DDS。executor 以 10 ms 为目标周期处理五个订阅和一个航向校正开关服务，发布底盘状态和舵机命令回执。底盘状态为 10 Hz，约每秒探测一次 Agent。 |
| 底盘控制任务 | `chassis_control` 在 200 Hz 闭环中读编码器，更新里程计、四轮目标及 PWM。启用 IMU 时，定距平移按消息中的最大角速度限制回正速度，键盘平移的回正上限为 30°/s。 |
| IMU 采样任务 | ICM-42670-P 对陀螺仪信号做 25 Hz 低通滤波。独立任务以约 100 Hz 读取样本，静止标定三轴零偏及铅垂方向，按实际采样间隔积分绕铅垂轴的角速度。底盘控制任务读取最近的有效结果。 |
| 舵机任务 | `servo` 独立更新两路插值指令，50 Hz 输出。新目标可替换旧目标，ROS 回调随后就能继续接收指令。 |

上电后先初始化底盘和舵机，再等待 Agent。若 Agent 失联或 ROS 执行出错，固件锁存底盘急停，保持舵机最后的 PWM 并退出通信任务。恢复 Agent 后重启板卡。UART0 的文本控制台由 `sdkconfig.defaults` 中的 `CONFIG_ESP_CONSOLE_NONE=y` 关闭。

## 修改通信配置

- `app-colcon.meta` 设置自定义串口传输和中间件资源。源消息位于 `microros_ws/extra_ros_packages/chassis_interfaces`，正式固件通过相对链接引用。
- 修改消息字段时，在已加载 ESP-IDF 的 `ros_firmware/` 中运行 `idf.py clean-microros`，再重新构建烧录。在树莓派重编同一版本的消息包并重新加载工作区。只有注释变化时，消息布局保持兼容。
- 航向校正默认关闭。开启后，定距平移、原地转向和移动掉头都用段首陀螺仪读数作为相对航向基准，轮编码器提供车体系平移量。底盘用陀螺仪航向将其换算成场地位移。连续速度控制只在纯平移期间保持段首方向。静止时，加速度计提供铅垂方向，陀螺仪积分给出绕该轴的转角。[ICM-42670-P 数据手册](https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/ds-000451-icm-42670-p.pdf)
- 电池监测待实现，ADC 转 mV 所需的分压比须实测或查板卡原理图。现有速度超时、故障锁存和失联停车分别由底盘与通信任务处理。物理安全回路由整机另行设计。

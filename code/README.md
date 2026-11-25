# 机器人项目上手指南

在开发电脑上烧录 ESP32，在树莓派上启动 ROS 2 Jazzy。两台设备通过 USB 串口连接。每一步都有对应的操作手册和完成标志。

| 顺序 | 在哪里操作 | 操作手册 | 完成标志 |
|---|---|---|---|
| 1 | 开发电脑 | [烧录 ESP32 正式固件](esp32_chassis/README.md) | 镜像写入并通过校验，板卡复位 |
| 2 | 树莓派 | [连接底盘并测试控制](microros_ws/README.md) | 收到 `/chassis/status`，架空测试时可以停车、低速移动 |
| 3 | 树莓派 | [部署相机、启动视觉并扫码](QR_scan_picture/README.md) | 收到 ROS 图像，按指令保存解码原文和现场截图 |
| 4 | 树莓派 | [启动无雷达自动搬运](microros_ws/README_AUTO.md) | 识别 START、搬运指定货架、识别 END |

**已看到 `Project build complete` 的队友从 [连接 USB 并烧录](esp32_chassis/README.md#连接-usb-并烧录) 继续。** 已经在树莓派编好 Agent 和消息包的队友，从 [启动 Agent](microros_ws/README.md#连接-esp32) 继续。

## 团队分工

- **ESP32** 运行 `esp32_chassis/ros_firmware/`，执行底盘动作与举升舵机指令。
- **树莓派** 的工作目录为 `~/microros_ws`。路径规划、雷达定位和任务调度包放在 `src/`。`exmaple/` 保存可运行的底盘控制示例。
- **视觉** 在树莓派的 `~/QR_scan_picture/` 独立运行。单张照片自检和比赛 ROS 节点共用同一套解码规则。

整车联调顺序为确认 `START`、沿规划路线到货架、扫码核对身份、对准举升、运至目的区放下。总控负责三分钟计时和动作衔接。视觉验收需保存本组 `START`、四个货架和 `END` 的解码结果截图。[二维码与场地要求](<../doce/2. DASE7503 Group Project_QR Code and Gamefield.pdf>)

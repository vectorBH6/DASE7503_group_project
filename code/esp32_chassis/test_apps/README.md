# ESP32 独立硬件测试

每个子目录都是可以单独烧录的 ESP-IDF 工程。仅在排查相应硬件时选择一个；完成测试后重新烧录 `esp32_chassis/ros_firmware/` 才能让树莓派控制整车。电机测试先架空四轮，备好物理断电方式。检查舵机行程时卸下可能卡住的负载。

## 烧录选定的测试工程

在已加载 ESP-IDF v5.5.5 的开发电脑终端执行。下面以 `board_info` 为例，换成表中需要测试的目录。首次配置选 `esp32s3`；用板卡实际的 USB 串口替换示例路径。

```bash
cd ~/DASE7503_group_project/code/esp32_chassis/test_apps/board_info
idf.py set-target esp32s3
idf.py build
idf.py -p /dev/ttyUSB0 flash
```

除了 `microros_serial_test`，其余测试用 `idf.py -p /dev/ttyUSB0 monitor` 看输出或按键，`Ctrl+]` 退出。串口同一时刻由一个程序占用。

| 工程 | 怎么测 | 预期现象 |
|---|---|---|
| `board_info` | 上电读取启动报告 | ESP32-S3、4 MB Flash、2 MB PSRAM，电机保持静止 |
| `motor_smoke_test` | `1/a`、`2/b`、`3/c`、`4/d` 分别测试 M1～M4 的 A/B 输入。单按一个键，`s` 停止 | 对应车轮以 60% 占空比运行 500 ms 后停止。记下轮位和方向。若不动，检查供电与接线 |
| `encoder_test` | 断开电机电源，保留 USB 和编码器接线，每次用手正转、反转一个轮子各一圈 | 每 500 ms 输出四路计数。只有对应通道改变，反转时增量符号相反。本组 13 线、1:20 减速电机每轮约 1040 次 |
| `servo_test` | 棕线 GND、红线 5V、黄线信号，断电接线。S1 用 `1`～`5`，S2 用 `a`～`e` | 依次为 0、45、90、135、180°。`q/w` 微调 S1、`o/p` 微调 S2，每次 25 μs。`x` 关闭输出；卡滞、发热或顶到机构立即停止 |
| `imu_test` | 静置后慢慢倾斜板卡 | WHO_AM_I 为 `0x67`。每 200 ms 更新，静止时加速度模长约 1 g、角速度接近 0。识别失败先记录 I²C 地址和返回值 |
| `microros_serial_test` | 关闭串口监视器，在已配置的树莓派启动串口 Agent，重启 ESP32，再执行 `ros2 topic echo /esp32_test std_msgs/msg/Int32` | `data` 每秒递增。此程序只测试通信 |
| `chassis_control_test` | 按 [键位与轮序验收](chassis_control_test/README.md) 测试 | 对照四轮目标、实测速度和动作终态检查底盘 |

串口测试的首次构建会下载 micro-ROS 组件。若报缺少 Python 模块，在当前 ESP-IDF 环境执行 `python -m pip install catkin_pkg lark-parser empy`。编码器标称参数可查 [雅博 310 电机资料](https://www.yahboom.net/public/upload/upload-html/1744700910/Motor%20introduction%20and%20usage.html)。

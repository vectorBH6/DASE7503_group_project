# 在开发电脑上烧录 ESP32

板卡为 Yahboom YB-ECT01-V2.0，芯片为 ESP32-S3。正式工程在 `ros_firmware/`。以下命令在开发电脑的 Ubuntu Bash 终端执行。**已经看到 `Project build complete` 时，从本页「连接 USB 并烧录」继续。**

## 首次安装工具

新电脑安装 ESP-IDF v5.5.5。已有 `~/esp/esp-idf-v5.5.5` 且已完成安装时，直接编译即可。

```bash
unset IDF_PATH IDF_TOOLS_PATH
sudo apt update
sudo apt install -y git wget flex bison gperf python3 python3-pip python3-venv cmake ninja-build ccache libffi-dev libssl-dev dfu-util libusb-1.0-0
mkdir -p ~/esp
git clone --branch v5.5.5 --recursive https://github.com/espressif/esp-idf.git ~/esp/esp-idf-v5.5.5
cd ~/esp/esp-idf-v5.5.5
./install.sh esp32s3
```

## 编译正式固件

在 ESP-IDF 专用终端加载工具并进入正式工程。确认版本输出为 `ESP-IDF v5.5.5`。

```bash
unset IDF_PATH IDF_TOOLS_PATH
source ~/esp/esp-idf-v5.5.5/export.sh
cd ~/DASE7503_group_project/code/esp32_chassis/ros_firmware
idf.py --version
```

首次配置工程或更换芯片目标时运行 `idf.py set-target esp32s3`。之后每次修改固件只需运行：

```bash
idf.py build
```

完成标志是 `Project build complete` 和 `build/esp32_chassis_ros.bin`。如果 CMake 仍引用以前的工具安装路径，将旧 `build/` 移到工程外备份后再编译。首次生成 micro-ROS 库需要联网。

## 连接 USB 并烧录

1. 用支持数据传输的 USB 线将控制板的 **USB 转串口接口接到开发电脑**。使用 VMware 时，在「虚拟机 → 可移动设备 → 板卡的 USB 设备」选择「连接（从主机断开）」。
2. 在刚才的终端执行下面的命令。比较板卡插入前后的输出，确认新增的端口。空输出表示 Ubuntu 还没识别到 USB 串口，先检查接线和虚拟机的设备连接。`ttyS0`～`ttyS31` 可以忽略。

```bash
ls -1 /dev/ttyUSB* /dev/ttyACM* 2>/dev/null
```

3. 关闭占用该串口的 Agent 或监视器。使用上一步识别出的路径烧录。**仅当板卡显示为 `/dev/ttyUSB0` 时**原样执行下例，其他端口请替换路径。

```bash
idf.py -p /dev/ttyUSB0 flash
```

看到 `Hash of data verified`、随后复位且命令正常退出，即完成烧录。若提示 `Permission denied`，运行 `sudo usermod -aG dialout "$USER"` 后重新登录。若换过终端，重新加载本页的 ESP-IDF 环境并进入 `ros_firmware/` 即可继续烧录。

**接下来用电脑做 ROS 联调时，将 USB 线留在电脑上。** 从 [正式固件手册第 2 步](ros_firmware/README.md#2-在电脑终端-a-启动-agent) 开始，依次启动 Agent、检查状态、用 WASD 或单条指令控制。要改由树莓派接管时，再把 USB 线移到树莓派。

## 固件开发参考

| 需要改什么 | 位置 |
|---|---|
| micro-ROS 节点与通信行为 | [固件架构](docs/architecture.md) · [正式入口](ros_firmware/main/app_main.c) |
| 驱动、轮序、单位与 C API | [组件接口](docs/interfaces.md) · [引脚分配](docs/pinout.md) |
| 轮速或定距精度 | [PID 调参](docs/control_tuning.md) |
| 独立检查电机、编码器、舵机或串口 | [硬件测试手册](test_apps/README.md) |

编译时保留电脑仓库中 `esp32_chassis/` 和 `microros_ws/` 的相对位置。正式工程通过 `ros_firmware/extra_ros_packages` 链接复用树莓派的消息定义。根目录的 `main/` 是单独的底盘调试入口。

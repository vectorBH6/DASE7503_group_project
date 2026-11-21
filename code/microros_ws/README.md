# 在树莓派上连接和控制底盘

适用系统为 Ubuntu 24.04 ARM64、ROS 2 Jazzy。工作区放在 `~/microros_ws`。**已经能找到 `micro_ros_agent` 并导入 `chassis_interfaces` 时，从「连接 ESP32」开始。**

## 首次准备

<details>
<summary>新树莓派：安装 Jazzy、复制源码、编译 Agent 和消息包</summary>

**安装 ROS。** 在树莓派的 Bash 终端执行。已经装好 Jazzy 和开发工具时从复制源码继续。[ROS 2 Jazzy 官方安装说明](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)

```bash
sudo apt update
sudo apt install -y locales software-properties-common curl git rsync build-essential cmake python3
sudo locale-gen en_US.UTF-8
sudo update-locale LANG=en_US.UTF-8
export LANG=en_US.UTF-8
sudo add-apt-repository -y universe

DASE_ROS_APT_SOURCE_VERSION="$(curl -fsSL https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | python3 -c 'import json, sys; print(json.load(sys.stdin)["tag_name"])')"
curl -fL -o /tmp/dase-ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/$DASE_ROS_APT_SOURCE_VERSION/ros2-apt-source_$DASE_ROS_APT_SOURCE_VERSION.noble_all.deb"
sudo dpkg -i /tmp/dase-ros2-apt-source.deb
sudo apt update
sudo apt upgrade
```

软件源就绪后安装 ROS 和构建工具。

```bash
sudo apt install -y ros-jazzy-ros-base ros-dev-tools python3-colcon-common-extensions python3-rosdep python3-vcstool ros-jazzy-rosidl-default-generators ros-jazzy-geometry-msgs ros-jazzy-std-msgs
source /opt/ros/jazzy/setup.bash

if [ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]; then
  sudo rosdep init
fi
rosdep update

printenv ROS_DISTRO
command -v python3
command -v colcon
python3 -c 'import rclpy; print("rclpy OK")'
```

**复制源码。** 在开发电脑执行，将 `pi@树莓派IP` 换成实际地址。只传工作区源码，在树莓派本机生成 ARM 构建产物。

```bash
cd ~/DASE7503_group_project/code
rsync -av --exclude='build*/' --exclude='install/' --exclude='log/' --exclude='__pycache__/' microros_ws/ pi@树莓派IP:microros_ws/
```

如果之前误传了电脑的 `build/`、`install/`、`log/`，先将这三个目录移出工作区备份。树莓派上已编好的目录可以继续用。`extra_ros_packages/chassis_interfaces/` 随工作区复制，保留其中的 `package.xml` 和 `msg/`。

**回到树莓派编译 Agent 和消息包。** 使用系统 Python，逐段确认成功后再继续。

```bash
source /opt/ros/jazzy/setup.bash
cd ~/microros_ws
mkdir -p src
if [ ! -d src/micro_ros_setup ]; then
  git clone --branch jazzy https://github.com/micro-ROS/micro_ros_setup.git src/micro_ros_setup
fi

rosdep install --from-paths src/micro_ros_setup --ignore-src -y --rosdistro jazzy
colcon build --packages-select micro_ros_setup --executor sequential
source install/local_setup.bash

ros2 run micro_ros_setup create_agent_ws.sh
ros2 run micro_ros_setup build_agent.sh --executor sequential
source install/local_setup.bash

rosdep install --from-paths extra_ros_packages --ignore-src -y --rosdistro jazzy
colcon build --base-paths extra_ros_packages --packages-select chassis_interfaces --executor sequential
source install/local_setup.bash

ros2 pkg prefix micro_ros_agent
python3 -c 'from chassis_interfaces.msg import ChassisStatus, RelativeMove, ServoCommand, ServoStatus; print("消息导入成功")'
```

最后应输出 Agent 的安装路径和「消息导入成功」。若 Pi 的 Agent 已可用，只需用最后的 `extra_ros_packages` 构建步骤补齐消息。消息包移动过路径时，首次编译加 `--cmake-clean-cache`。

</details>

## 连接 ESP32

**终端 A** 接好已烧录正式固件的控制板，查询树莓派识别到的 USB 串口。通过拔插确认板卡，尤其在同时连接雷达时。

```bash
ls -1 /dev/ttyUSB* /dev/ttyACM* 2>/dev/null
```

下文以 `/dev/ttyUSB0` 为例。如果板卡对应其他端口，检查权限和启动 Agent 时都使用实际路径。

**首次使用或 Agent 报 `open device error ... errno: 13` 时，先检查串口权限。** 在树莓派上执行：

```bash
ls -l /dev/ttyUSB0
id -nG
```

如果第一行显示设备属组为 `dialout`，而第二行没有 `dialout`，将当前用户加入该组：

```bash
sudo usermod -aG dialout "$USER"
```

**退出树莓派账号并重新登录**（通过 SSH 连接时，断开后重新连接）。在新会话运行 `id -nG`，确认输出包含 `dialout`。已有权限的用户直接继续。

**启动 Agent。** 在终端 A 用普通用户加载 ROS 工作区并启动串口通信：

```bash
source /opt/ros/jazzy/setup.bash
cd ~/microros_ws
source install/local_setup.bash
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
```

Agent 显示 `running...` 后，保持终端 A 运行，随后重启 ESP32。

**终端 B** 在树莓派查看状态，随后也在这个终端发送控制命令。

```bash
source /opt/ros/jazzy/setup.bash
cd ~/microros_ws
source install/local_setup.bash
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
ros2 node list
ros2 topic echo /chassis/status chassis_interfaces/msg/ChassisStatus --once
```

看到 `/esp32_chassis` 和 `fault: 0` 后，先架空四轮测试急停和解除，再试低速移动。Agent 断线后，恢复 Agent 并重启 ESP32。

## 常用控制命令

| 操作 | 命令 |
|---|---|
| 急停 / 解除手动急停 | `python3 exmaple/esp32_control.py estop` / `python3 exmaple/esp32_control.py clear` |
| 前进 150 mm | `python3 exmaple/esp32_control.py move --dx-mm 150 --linear-cm-s 8` |
| 左移 100 mm | `python3 exmaple/esp32_control.py move --dy-mm 100 --linear-cm-s 8` |
| 逆时针旋转 45° | `python3 exmaple/esp32_control.py move --yaw-deg 45 --angular-deg-s 30` |
| 连续前进 1 秒 | `python3 exmaple/esp32_control.py velocity --vx-cm-s 5 --seconds 1` |
| 键盘遥控 | `python3 exmaple/keyboard_teleop.py` |
| 键盘遥控、举升与扫码 | `python3 exmaple/keyboard_lift_scan.py` |

`move` 的距离或旋转角参数取负值即可反向。键盘必须在交互式终端运行：`w/s` 前后、`a/d` 旋转、`q/e` 平移、`x/空格` 停止、`z/c` 急停/解除、Ctrl+C 退出；`g/h` 调平移速度，`t/y` 调旋转速度。按键重复维持运动，700 ms 无方向键会发零速度。

### 用同一个键盘举升和扫码

在开发电脑的仓库根目录执行以下命令，把两个脚本一起传到树莓派已有的 `~/microros_ws/exmaple/`。已部署 Agent、消息包和视觉节点的 Pi 可直接运行。

```bash
scp code/microros_ws/exmaple/{keyboard_teleop,keyboard_lift_scan}.py pi@pi:microros_ws/exmaple/
```

保持上文的 Agent 运行。树莓派各终端使用相同的 `ROS_DOMAIN_ID` 和 `RMW_IMPLEMENTATION`。如果相机和扫码节点已经在运行，可以直接启动遥控。首次启动时分别在两个终端执行以下命令。

```bash
# 相机终端
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
bash ~/QR_scan_picture/vision.sh camera
```

```bash
# 扫码终端
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
bash ~/QR_scan_picture/vision.sh scan
```

在另一个树莓派终端启动遥控。

```bash
source /opt/ros/jazzy/setup.bash
cd ~/microros_ws
source install/local_setup.bash
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
python3 exmaple/keyboard_lift_scan.py
```

| 按键 | 操作 |
|---|---|
| `j` / `k` | 举升 / 放下。默认向 S1 发送 100° / 80° 目标，限速 20°/s。终端显示固件是否接受目标。 |
| `n` | 对准一个作业二维码后按一次。终端会显示识别原文和截图路径，超时会显示原因。识别期间仍可驾驶和停车。 |
| `?` | 显示所有驾驶按键和当前舵机设置。 |

100° 和 80° 是在 90° 中位附近空载试方向的初始值。首次平滑指令从假定的 90° 起步。实车上先确认机构允许这段行程，再按实测行程修改 `exmaple/keyboard_lift_scan.py` 顶部的 `LIFT_UP_ANGLE_DEG`（j 举升）和 `LIFT_DOWN_ANGLE_DEG`（k 放下），保存后重启遥控脚本即可生效。单次试调也可用 `python3 exmaple/keyboard_lift_scan.py --up-angle 80 --down-angle 100` 覆盖默认值。接在 S2 时加 `--servo-id 2`，调整限速用 `--servo-speed`。底盘急停后遥控器会拦住新的举升指令，舵机仍会执行此前已接受的目标。

默认扫码证据保存在 `~/QR_scan_picture/DASE7503_QR_Vision_single/results/`。首次配置相机和解码依赖见[视觉部署说明](../QR_scan_picture/README.md)。

### 舵机操作（S1 / S2）

项目已在 **S1** 上验证过 MG996R 舵机。看 ESP32 板上舵机插头旁的标记选择编号：**S1（GPIO8）用 `--id 1`，S2（GPIO21）用 `--id 2`**。两个接口均由正式固件支持。

保持终端 A 的 Agent 运行，在树莓派已加载工作区的**终端 B** 操作。首次平滑指令从假定的 90° 中位起步，先确认机构可以安全到达中位。下面以 S1 空载测试为例：

```bash
cd ~/microros_ws
python3 exmaple/esp32_control.py servo --id 1 --angle 90 --speed-deg-s 20
```

`--angle` 是目标角度（整数 0～180°），`--speed-deg-s` 限制指令变化速度（1～180°/s），省略时直接设置目标。脚本显示 `S1: accepted=True` 表示固件已接受指令。舵机没有实际角度反馈，举升和放下各用多少度需要按实车行程标定。

## 团队开发

`exmaple/` 是可运行示例。路径规划、雷达和调度包放在 `src/<包名>/`，在各自的 `package.xml` 声明依赖。上游的 `src/micro_ros_setup/`、`src/uros/` 由 Agent 构建流程管理。底盘和舵机的话题、单位及故障处理见 [ROS 接口](docs/interfaces.md)。

例如，队友**创建了** `src/path_planning` 包后，可在已加载工作区的终端运行：

```bash
rosdep install --from-paths src/path_planning extra_ros_packages --ignore-src -y --rosdistro jazzy
colcon build --base-paths src extra_ros_packages --packages-up-to path_planning --executor sequential
source install/local_setup.bash
```

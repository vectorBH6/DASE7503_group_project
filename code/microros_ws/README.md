# 在树莓派上连接和控制底盘

完成底盘与相机部署后，在树莓派执行 `bash ~/microros_ws/lab.sh run`。这一条命令会接入设备，扫码并完成全场搬运。[树莓派自动搬运操作指南](README_AUTO.md)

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

`move` 的距离或旋转角参数取负值即可反向。

### 松键即发停车指令

保持树莓派上的 Agent 运行，退出之前的键盘遥控程序。用 FileZilla 将 `code/microros_ws/exmaple/keyboard_teleop.py` 上传到树莓派的 `~/microros_ws/exmaple/`。在有 Python 3、Tk 和 SSH 客户端的开发电脑上，从仓库根目录运行下列命令，把最后一个参数换成平时登录树莓派的 SSH 地址。

```bash
python3 code/microros_ws/exmaple/keyboard_remote.py 用户名@树莓派地址
```

在终端完成 SSH 登录，窗口显示「已连接底盘」后点击窗口。停车时轻按字母 `h`，若使用初始速度，窗口会显示树莓派回执「平移速度=12 cm/s」。按 `g` 恢复到 13 cm/s。按住字母 `w/s` 前后移动、`q/e` 左右平移、`a/d` 左右转向。松开正在控制的字母键或切出窗口，Pi 收到事件就发布零速度。实际停稳还受网络延迟和底盘减速影响。`x` 或空格停车，`z/c` 急停或解除。平移默认 13 cm/s，`g/h` 每档增减 1 cm/s；旋转默认 15°/s，`t/y` 每档增减 5°/s。

窗口用 8 ms 区分长按时产生的重复事件和真正的松键。若 Pi 连续约 200 ms 没有处理到窗口心跳，会发送零速度并重新握手。看到「键盘连接已就绪」后，松开原按键，再按一次即可继续。若 10 秒内握手未完成，关闭遥控窗口并重新启动。

在普通 SSH 终端直接运行 `python3 exmaple/keyboard_teleop.py` 时，终端只提供按键字符。六个方向键单击后约 80 ms 自动发零速度；长按依靠重复字符续行，最后一次重复后约 120 ms 发零速度。系统开始重复按键前可能短暂停顿。

### 定距动作和手动平移的 IMU 航向校正

首次部署时，在开发电脑重新编译并烧录 `ros_firmware`，然后用 FileZilla 将 `code/microros_ws/exmaple/esp32_control.py` 上传到树莓派的 `~/microros_ws/exmaple/`。开关使用 ROS 2 标准服务，可以沿用现有消息包。[固件烧录步骤](../esp32_chassis/ros_firmware/README.md)

新版固件每次上电默认关闭航向校正。让车在平地上静止约 2 秒，供板载陀螺仪估算零偏。开启后，定距平移、原地转向和边走边转都以陀螺仪测量本次动作的实际转角。保持终端 A 的 Agent 运行，在已加载 ROS 和工作区的终端 B 按需开启。

```bash
python3 exmaple/esp32_control.py imu on
```

收到板卡确认后，可以前进 10 cm。

```bash
python3 exmaple/esp32_control.py move --dx-mm 100 --linear-cm-s 8
```

要检查板子能否测到偏转，可以先停车，记下 `imu on` 回执里的 `gyro_yaw_deg` 和 `epoch`。从上方看，将整车逆时针转约 15° 并停稳，再执行一次 `imu on`。两次 `epoch` 相同时，第二次的 `gyro_yaw_deg` 应增加约 15°。停车时 `active=0`，下一个平移命令才开始保持航向。

实车检查回正时，可执行 `python3 exmaple/esp32_control.py move --dx-mm 500 --linear-cm-s 8 --angular-deg-s 30`。已开启校正且动作仍在执行时，在另一终端再次运行 `imu on` 会显示本段 `active=1`、实测偏角 `deviation_deg` 和回正速度指令 `correction_deg_s`。例如持续偏左 15° 时，偏角为正，回正指令应为负。另一终端也可运行 `python3 exmaple/esp32_control.py imu watch`，连续观察底盘航向、角速度和左右轮的目标速度差。

也可以在开发电脑的遥控窗口按住 `w`。每次平移以起步时的车头方向为 0°，偏左时向右修，偏右时向左修。持续按住同一方向会保留基准；松开再按会开始新的一段。主动转向时由用户控制转角，转完后的下一段平移重新取零。

开关在本次上电期间有效。以下命令恢复原有的编码器控制。

```bash
python3 exmaple/esp32_control.py imu off
```

实车验证时，可在地面标出 10 cm，对比开关前后的车头偏角和实际距离。停车后把车转向另一条标线，再发一次前进命令，可检查第二段是否保持新的方向。距离仍由轮编码器估算，轮子打滑会影响实车位移。[ROS 服务接口](docs/interfaces.md)

### 看实时画面遥控、举升和扫码

**一键启动。** 在树莓派编好底盘工作区并部署相机后，把本目录的 `teleop.sh` 放到 `~/microros_ws/`。接好 ESP32，让小车保持静止，在树莓派桌面或交互式 SSH 终端运行。[相机安装说明](../QR_scan_picture/README.md)

```bash
bash ~/microros_ws/teleop.sh /dev/ttyUSB0
```

只有一个 USB 串口时会自动选中。若还接着雷达，可用 `bash ~/microros_ws/teleop.sh /dev/ttyUSB0` 指定 ESP32 的实际端口。串口缺少读写权限时，脚本通过 `sudo setfacl` 给当前用户授权。收到底盘反馈并确认 IMU 航向校正开启后，脚本在后台启动扫码节点，在当前终端运行键盘遥控。按 `Ctrl+C` 退出时会一并关闭本次启动的后台进程。Agent 和扫码节点的启动日志在 `~/microros_ws/log/teleop/`。

**手动分步启动。** 首次部署或更新时，用 FileZilla 将 `code/microros_ws/exmaple/` 中的 `keyboard_teleop.py` 和 `keyboard_lift_scan.py` 上传到树莓派的 `~/microros_ws/exmaple/`，将 `code/QR_scan_picture/vision_view.py` 上传到 `~/QR_scan_picture/`。[相机安装说明](../QR_scan_picture/README.md)

保持底盘 Agent 运行，在树莓派终端启动遥控和相机预览。预览会复用正在发布的相机，缺少图像发布者时会自动启动相机。

```bash
source /opt/ros/jazzy/setup.bash
cd ~/microros_ws
source install/local_setup.bash
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
python3 exmaple/keyboard_lift_scan.py
```

在树莓派桌面终端启动时，程序会打开浏览器预览。把画面和终端并排放置，点击终端后用键盘驾驶。通过纯 SSH 终端使用点动模式时，可在登录时加 `-L 8765:127.0.0.1:8765`，再在开发电脑打开 `http://127.0.0.1:8765/?teleop`。

若要按 `n` 识别二维码，在树莓派上另开终端启动扫码节点。已运行的扫码节点可以继续使用。

```bash
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
bash ~/QR_scan_picture/vision.sh scan
```

| 按键 | 操作 |
|---|---|
| `a` / `d` | 向左 / 向右平移。 |
| `q` / `e` | 原地向左（逆时针）/ 向右（顺时针）旋转。 |
| `j` / `k` | `j` 抬高到 0°，`k` 放下到 145°。默认使用 S2，限速 50°/s。终端显示固件是否接受目标。 |
| `n` | 对准一个作业二维码后按一次。终端会显示识别原文和截图路径，超时会显示原因。识别期间仍可驾驶和停车。 |
| `?` | 显示所有驾驶按键和当前舵机设置。 |

首次平滑指令从假定的 90° 中位起步。先空载确认机构允许这段行程。调整默认值时，在 `exmaple/keyboard_lift_scan.py` 顶部修改举升角 `LIFT_UP_ANGLE_DEG`、放下角 `LIFT_DOWN_ANGLE_DEG` 或两者共用的限速 `LIFT_SPEED_DEG_S`，更新到树莓派后重启遥控。使用树莓派终端脚本时，也可以用 `--up-angle` 和 `--down-angle` 临时指定目标，接在 S1 时加 `--servo-id 1`，调整限速用 `--servo-speed`。底盘急停后遥控器会拦住新的举升指令，舵机仍会执行此前已接受的目标。

默认扫码证据保存在 `~/QR_scan_picture/DASE7503_QR_Vision_single/results/`。首次配置相机和解码依赖见[视觉部署说明](../QR_scan_picture/README.md)。

### 自动扫码对接

四架共用扫码和 IMU 对正逻辑，起终点只识别 `START` 和 `END` 二维码。全程使用更新包附带的测距模型。[实验室自动搬运指南](README_AUTO.md) · [单目近距测量](README_QR_DISTANCE.md)

### 舵机操作（S1 / S2）

项目已在 **S1** 上验证过 MG996R 舵机。看 ESP32 板上舵机插头旁的标记选择编号：**S1（GPIO8）用 `--id 1`，S2（GPIO21）用 `--id 2`**。两个接口均由正式固件支持。

保持终端 A 的 Agent 运行。在树莓派的**终端 B** 先加载 ROS 2 Jazzy 和项目工作区。

```bash
source /opt/ros/jazzy/setup.bash
cd ~/microros_ws
source install/local_setup.bash
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
```

本项目举升机构的目标角度为 **0° 抬高，145° 下降**。首次平滑指令从假定的 90° 中位起步。先空载确认机构允许这段行程，再按需要执行对应动作。

**抬高至 0°（S1）**

```bash
python3 exmaple/esp32_control.py servo --id 1 --angle 0 --speed-deg-s 20
```

**下降至 145°（S1）**

```bash
python3 exmaple/esp32_control.py servo --id 1 --angle 145 --speed-deg-s 20
```

`--angle` 是目标角度（整数 0～180°），`--speed-deg-s` 限制指令变化速度（1～180°/s），省略时直接设置目标。脚本显示 `S1: accepted=True` 表示固件已接受指令。舵机没有实际角度反馈，请观察机构确认是否到位。

排查键盘举升时，可在树莓派另一个已加载工作区的终端运行 `ros2 topic echo /servo/status`，对照遥控输出中的请求号和目标角度。固件收到目标后就回报接受或拒绝，平滑动作可能仍在进行。若 5 秒内没有对应回执，该次命令的执行情况未知；如果同时出现底盘状态超时，可用 `ros2 topic hz /chassis/status` 检查是否仍有约 10 Hz 的底盘回报。

## 团队开发

`exmaple/` 是可运行示例。路径规划、雷达和调度包放在 `src/<包名>/`，在各自的 `package.xml` 声明依赖。上游的 `src/micro_ros_setup/`、`src/uros/` 由 Agent 构建流程管理。底盘和舵机的话题、单位及故障处理见 [ROS 接口](docs/interfaces.md)。

例如，队友**创建了** `src/path_planning` 包后，可在已加载工作区的终端运行：

```bash
rosdep install --from-paths src/path_planning extra_ros_packages --ignore-src -y --rosdistro jazzy
colcon build --base-paths src extra_ros_packages --packages-up-to path_planning --executor sequential
source install/local_setup.bash
```

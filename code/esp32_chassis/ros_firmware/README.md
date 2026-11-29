# ESP32 正式固件 · 电脑 ROS 2 联调手册

用 Ubuntu 开发电脑通过 USB 控制 ESP32-S3 底盘和舵机。**这一轮测试，板子一直插在电脑上。** 完成后可把 USB 线移到树莓派，由已配置好的树莓派接管。

| 你现在看到什么 | 从哪里继续 |
|---|---|
| 第一次给板子写入正式固件 | 第 1 步，编译并烧录 |
| 只看到 `Project build complete` | 已编译，在第 1 步执行烧录 |
| 已看到写入校验、板卡正常复位，或已确认板上装有这份固件 | 第 2 步，启动电脑 Agent |
| 启动 Agent 时报 `Package 'micro_ros_agent' not found` | 第 2 步，加载**电脑项目**工作区 |
| 终端 B 已读到 `/chassis/status`，且 `fault: 0` | 第 4 步，测试急停，再选键盘或单条指令 |

## 1. 开发电脑 · 编译并烧录

打开 **ESP-IDF 终端**。新电脑先完成一次 [ESP-IDF v5.5.5 安装](../README.md#首次安装工具)。已安装的电脑执行：

```bash
unset IDF_PATH IDF_TOOLS_PATH
source ~/esp/esp-idf-v5.5.5/export.sh
cd ~/DASE7503_group_project/code/esp32_chassis/ros_firmware
```

首次配置此工程时运行 `idf.py set-target esp32s3`，再运行 `idf.py build`。如果更新已有工程后提示 `Rebuild the cached micro-ROS library`，请运行 `idf.py clean-microros`，再运行 `idf.py reconfigure build`。这会重新下载并按本项目的 `app-colcon.meta` 构建 micro-ROS 库，让速度和舵机等指令有足够的接收空间。

看到 `Project build complete` 后可烧录。把板卡的 USB 转串口接口接到电脑，使用 VMware 时将该 USB 设备连接到 Ubuntu。查询插入板子后新增的端口：

```bash
ls -1 /dev/ttyUSB* /dev/ttyACM* 2>/dev/null
```

若无输出，先检查数据线和 VMware 的 USB 连接。如果板卡显示为 `/dev/ttyUSB0`，执行下例。**若实际路径不同，把本页 `flash` 和 `serial --dev` 两处的端口一起换掉。**

```bash
idf.py -p /dev/ttyUSB0 flash
```

看到 `Hash of data verified`，随后板卡复位、命令正常退出，即可关闭 ESP-IDF 终端。UART0 接下来由 Agent 独占，请关闭占用此口的串口监视器。

## 2. 在电脑终端 A 启动 Agent

打开一个**新的电脑终端**。在 `v123456@v123456` 上，从下面第一行开始执行。电脑的工作区在仓库里面；`~/microros_ws` 是本组部署到树莓派时使用的路径。

```bash
cd ~/DASE7503_group_project/code/microros_ws
source /opt/ros/jazzy/setup.bash
source install/local_setup.bash
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
ros2 pkg prefix micro_ros_agent
```

最后一行应显示以 `/DASE7503_group_project/code/microros_ws/install/micro_ros_agent` 结尾的路径。看到它就启动 Agent：

```bash
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
```

**保持终端 A 运行，再按一次板卡的 RESET 键。** 接下来的命令全部在终端 B 执行。若此处报 `Package not found`，先用 `pwd` 确认当前路径，并重新执行上面第一段；若正确工作区从未编译，按页末的首次构建步骤补齐。

## 3. 电脑 ROS 终端 B · 确认板卡在线

再打开一个**新的电脑终端**，单独加载相同环境：

```bash
cd ~/DASE7503_group_project/code/microros_ws
source /opt/ros/jazzy/setup.bash
source install/local_setup.bash
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
ros2 node list
ros2 topic echo /chassis/status chassis_interfaces/msg/ChassisStatus --once --timeout 8
```

节点列表应包含 `/esp32_chassis`，下一条命令应打印一帧状态并退出。**确认 `fault: 0` 再试运动。** 如果等不到状态，检查终端 A 是否还在运行、板卡是否在 Agent 启动后复位，以及两个终端的工作区和 ROS 域是否一致。

## 4. 终端 B · 急停和 WASD

先架空四轮，接好电机电源。在终端 B **逐条执行**，第一条应显示「软件急停已锁存」，第二条应显示「手动急停已解除」。

```bash
/usr/bin/python3 exmaple/esp32_control.py estop
/usr/bin/python3 exmaple/esp32_control.py clear
```

在同一个终端启动键盘遥控，看到按键帮助后再按键：

```bash
/usr/bin/python3 exmaple/keyboard_teleop.py
```

| 键 | 动作 |
|---|---|
| `w` / `s` | 前进 / 后退 |
| `a` / `d` | 轻点原地向左 / 右微转，长按连续转向 |
| `q` / `e` | 向左 / 向右平移 |
| `g` / `h` | 平移速度每档增减 1 cm/s，范围 0～100 cm/s，初始 13 cm/s。 |
| `t` / `y` | 旋转速度每档增减 5 °/s，范围 0～180 °/s，初始 15 °/s。最高档按固件上限 3.14 rad/s 执行。 |
| 空格或 `x` | 发零速度停车，保留里程计 |
| `z` / `c` | 锁存急停 / 解除手动急停 |
| `?`，Ctrl+C | 显示帮助，退出遥控 |

在普通终端中，六个方向键单击后约 80 ms 自动发零速度，长按时最后一次重复后约 120 ms 发零速度。使用开发电脑的遥控窗口可在释放方向键时直接发零速度。[松键停车的操作步骤](../../microros_ws/README.md#松键即发停车指令)

**切换到下面的指令控制前，先按空格停车，再按 Ctrl+C 退出键盘。** 终端 A 继续运行。

## 5. 终端 B · 发送单条指令

从表中**选一条**执行，等它结束后再选下一条。脚本路径中的 `exmaple` 是仓库现有的目录名。底盘以车头为前，正 X 向前、正 Y 向左、正角度逆时针。

| 想做什么 | 在终端 B 执行 |
|---|---|
| 开启 / 关闭定距动作与键盘平移的 IMU 航向校正（上电静止约 2 秒后可开启，重启默认关闭） | `/usr/bin/python3 exmaple/esp32_control.py imu on` / `/usr/bin/python3 exmaple/esp32_control.py imu off` |
| 前进 150 mm | `/usr/bin/python3 exmaple/esp32_control.py move --dx-mm 150 --linear-cm-s 8` |
| 后退 150 mm | `/usr/bin/python3 exmaple/esp32_control.py move --dx-mm -150 --linear-cm-s 8` |
| 左移 130 mm | `/usr/bin/python3 exmaple/esp32_control.py move --dy-mm 130 --linear-cm-s 8` |
| 逆时针转 45° | `/usr/bin/python3 exmaple/esp32_control.py move --yaw-deg 45 --angular-deg-s 30` |
| 以 5 cm/s 前进 1 秒，随后停车 | `/usr/bin/python3 exmaple/esp32_control.py velocity --vx-cm-s 5 --seconds 1` |
| S1 平滑转向 90°，最大指令速度 20 °/s | `/usr/bin/python3 exmaple/esp32_control.py servo --id 1 --angle 90 --speed-deg-s 20` |
| S1 直接设置 90° 目标 | `/usr/bin/python3 exmaple/esp32_control.py servo --id 1 --angle 90` |

`move` 打印动作 ID、逐轮进度和结果。相同 `action_id` 下的 `state=2`（`ACTION_SUCCEEDED`）表示完成。要取消仍在执行的动作，另开一个已按第 3 步加载环境的终端，执行 `/usr/bin/python3 exmaple/esp32_control.py cancel --id 123`，将 `123` 替换为该动作实际打印的 ID。用空旷地面的实测距离检验位移精度。

舵机指令中的 `--id 1` 对应 S1，`--id 2` 对应 S2。先确认机构允许该角度且供电合适。`accepted=true` 表示板卡收到了目标；舵机没有实际角度反馈，举升到位要靠机构验证。

### 直接用 ROS 话题发消息

队友写自己的节点时也可从终端验证原生消息。退出键盘、确认没有正在进行的定距动作后，以下示例向 `/cmd_vel` 以 10 Hz 发 10 条低速前进指令，然后发零速度。`Twist` 使用 **m/s、rad/s**。

```bash
ros2 topic pub --rate 10 --times 10 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.05}}'
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist '{}'
```

固件对连续速度有 500 ms 超时保护。`/chassis/move` 和 `/servo/command` 分别接收定距与舵机的自定义消息。自写节点发送定距动作时，`request_id` 在本次板卡启动期间须非零且递增；用 `/chassis/status` 区分接收成功和动作完成。所有话题、消息类型及反馈字段见 [ROS 接口表](../../microros_ws/docs/interfaces.md)。

**结束测试**时先停车、退出控制脚本，最后在终端 A 按 Ctrl+C 关闭 Agent。固件在 Agent 失联后会锁存底盘急停，舵机保持最后的 PWM。再次连接时，先启动 Agent，再重启 ESP32。

<details>
<summary>仅在新的开发电脑上：构建缺失的 Agent 或消息包</summary>

先确认已装 ROS 2 Jazzy、colcon 和已初始化的 rosdep。打开新的 **ROS** 终端，进入电脑仓库的工作区。已有 Agent、只缺自定义消息时，从下面的第二段开始。

```bash
source /opt/ros/jazzy/setup.bash
cd ~/DASE7503_group_project/code/microros_ws
if [ ! -d src/micro_ros_setup ]; then
  git clone --branch jazzy https://github.com/micro-ROS/micro_ros_setup.git src/micro_ros_setup
fi
rosdep install --from-paths src/micro_ros_setup --ignore-src -y --rosdistro jazzy
colcon build --base-paths src/micro_ros_setup --packages-select micro_ros_setup --executor sequential
source install/local_setup.bash
ros2 run micro_ros_setup create_agent_ws.sh
ros2 run micro_ros_setup build_agent.sh --executor sequential
```

```bash
source /opt/ros/jazzy/setup.bash
cd ~/DASE7503_group_project/code/microros_ws
rosdep install --from-paths extra_ros_packages --ignore-src -y --rosdistro jazzy
colcon build --base-paths extra_ros_packages --packages-select chassis_interfaces --cmake-clean-cache --executor sequential
source install/local_setup.bash
ros2 pkg prefix micro_ros_agent
/usr/bin/python3 -c 'from chassis_interfaces.msg import ChassisStatus, RelativeMove, ServoCommand, ServoStatus; print("消息导入成功")'
```

</details>

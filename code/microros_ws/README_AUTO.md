# 实验室自动搬运

将本目录的 `lab.sh`、`exmaple/` 更新到树莓派 `~/microros_ws/`，保留派上实测的 `field.json`。退出键盘遥控。以下命令均在 `~/microros_ws` 执行。

## 1. 启动设备

终端 A 执行一次。看到「底盘、相机就绪」后，后续命令都在终端 B 执行。脚本加载 ROS 环境，复用已有数据，启动缺少的设备。

```bash
bash lab.sh up
```

有多个串口时，加 ESP32 的设备路径，例如 `bash lab.sh up /dev/ttyUSB0`。首次安装见[底盘说明](README.md)和[相机说明](../QR_scan_picture/README.md)。

## 2. 首次标定一架

四架的黑色码区均为 **4 × 4 cm**、安装位置相同时，选 B 做一次即可。下次安装未变，启动设备后直接跑全场。

| 命令 | 现场操作 |
|---|---|
| `bash lab.sh range` | 用同一张码，让车头标记依次距码面 **3、8、13 cm**，各按回车。8 cm 复核通过即保存，按 `q` 回车结束。[测距说明](README_QR_DISTANCE.md) |
| `bash lab.sh offset` | 把车摆在 B 架进叉中心线上，车头正对码，画面中只留 B 码。量出**当前位置到理想举升位还要直走多少厘米**，输入后自动写入公共偏移。 |

`offset` 和实车任务需要当前画幅的相机内参（`CameraInfo` 或 `field.json → vision.intrinsics`），以及镜头相对车体中心的 `vision.mount`（前、左、高用米，偏航、俯仰、横滚用度）。仓库模板中这些值留空，使用现场实测值。已有单架偏移的货架优先使用各自的值。

<details>
<summary>首次使用，相机还没有内参</summary>

有同画幅的标定结果时，把其中的 `vision.intrinsics` 填入 `field.json`。如需重标，可把不同角度的棋盘原图放在 `photos/`，按实际内角点数和格长改下面的示例，再从结果目录取 `camera_intrinsics.json`。

```bash
/usr/bin/python3 exmaple/rack_mission.py calibrate-camera --cols 8 --rows 6 --square-m 0.025 photos/*.png
```

</details>

## 3. 实车运行

**可选，单架对接**。把车放在 B 架进叉中心线上，距理想举升位 **30 cm**，执行 `bash lab.sh dock`。正面找不到目标时，净空允许才会左右各搜 30°。锁定后用 IMU 回正、横移、前进，在默认距举升位 **21.5 cm** 处停车。

**跑全场**。清空通道，核对木桩底座和货架位置。把车体中心放回蓝区中心，车头朝绿色卸货区，静止约 2 秒再执行：

```bash
bash lab.sh run
```

自动识别蓝色 START，按 **A → C → D → B** 搬运，最后识别橙色 END。默认无雷达，按地图沿 X 或 Y 平移，舵机用 S2。本机看模拟回放用 `bash lab.sh sim`。实车运行时可在派上打开网页，或通过 VS Code Remote 转发端口 `8766`。[实时导航](http://127.0.0.1:8766/navigation.html)

终端 B 按 **Ctrl+C** 中断任务。调试时发本次目录的 `events.jsonl`。若提示「新图 0 帧」，查终端 A 和相机启动日志。

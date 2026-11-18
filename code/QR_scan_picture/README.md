# 树莓派视觉部署与扫码留证

树莓派上的视觉目录是 `~/QR_scan_picture`。相机节点发布画面，`DASE7503_QR_Vision_single` 收到一次指令后读取新画面，识别一个作业码，保存带框截图和解码原文，再通知总控。底盘和 ESP32 可以单独启动。

## 1. 从开发电脑传到树莓派

本次更新包为开发电脑上的 `output/pi_setup/qr_vision_update.tar.gz`。用 FileZilla 将它传到树莓派的 `/home/pi/`，然后在树莓派执行：

```bash
mkdir -p ~/QR_scan_picture
tar -xzf ~/qr_vision_update.tar.gz -C ~/QR_scan_picture
```

以后在本地改代码时，可以直接从 `code/QR_scan_picture/` 把修改的源文件上传到 `/home/pi/QR_scan_picture/` 的对应位置。更新包包含本文、两个启动和安装脚本，以及 `DASE7503_QR_Vision_single/` 中的两个 Python 文件。新机安装脚本会按固定版本获取上游源码。

树莓派已有的 `DASE7503_QR_Camera/.native/` 是本机编译的相机驱动，`camera_ws/install/` 是本机编译的 ROS 相机节点，`results/` 是现场证据。FileZilla 选择上传源文件即可。先在旧的扫码、相机终端各按 Ctrl+C，避免同一个节点运行两份。

**这台已经能在 ROS 收到宽度 1280 的树莓派**，只需补一次解码依赖：

```bash
sudo apt update
sudo apt install -y python3-zxing-cpp python3-opencv ros-jazzy-cv-bridge
cd ~/QR_scan_picture
bash vision.sh photo DASE7503_QR_Camera/camera_check/after_focus.png
```

最后一条用回传的实拍图做离线自检，应打印 `START` 和四角像素。它不会生成比赛结果。随后直接进入第 2 步。

<details>
<summary>新树莓派首次安装（Ubuntu 24.04 ARM64、ROS 2 Jazzy）</summary>

断电后接好 Camera Module 3 排线，再开机。先确认 `/opt/ros/jazzy/setup.bash` 存在。在树莓派运行：

```bash
cd ~/QR_scan_picture
bash vision.sh setup
```

脚本安装系统 Python 依赖，在 `DASE7503_QR_Camera/.native/` 构建 Pi 版 libcamera（v0.5.2+rpt20250903），在 `camera_ws/` 用这份库构建 camera_ros（0.5.2）。已有可用的本地 libcamera 时复用它。源码与依赖下载需要网络。以上步骤在树莓派本机执行一次，完成标志为「扫码依赖已就绪」。

</details>

## 2. 启动与扫码

下列三个终端**都在同一台树莓派**。可用三个 SSH 窗口。各窗口沿用相同的 `ROS_DOMAIN_ID`。

**终端 A · 启动相机，保持运行**

```bash
cd ~/QR_scan_picture
bash vision.sh camera
```

看到 IMX708 配置为 `1280x720-RGB888`。脚本为 Camera Module 3 请求连续对焦。首次启动可能提示没有标定 YAML，读取二维码原文和像素位置可以继续。

**终端 B · 启动扫码节点，保持运行**

```bash
cd ~/QR_scan_picture
bash vision.sh scan
```

看到「等待 /vision/scan」和结果目录。默认一次最多等 10 秒。需要延长时，可将启动命令改为 `bash vision.sh scan --ros-args -p timeout_s:=20.0`。

**终端 C · 触发一次扫码**

```bash
cd ~/QR_scan_picture
bash vision.sh once
```

让一个完整二维码位于画面内，四周白边可见。终端 C 显示指令已发出，终端 B 会依次显示「开始扫码」和「识别成功」或具体失败原因。成功或超时后，换好目标再发下一条指令。等待中的重复指令沿用本次请求。

## 3. 找结果、接总控

FileZilla 右侧打开 **`/home/pi/QR_scan_picture/DASE7503_QR_Vision_single/results/`**。每次成功生成同名的 `.txt` 和 `.png`。文件名包含时间和码文，截图保留现场画面、二维码边框和解码原文。复扫会生成新文件。要为正式演示单独留一组证据，可在终端 B 启动时指定新目录：

```bash
bash vision.sh scan --ros-args -p output_dir:="$HOME/QR_scan_picture/results_game_01"
```

| 话题 | 消息 | 用途 |
|---|---|---|
| `/camera/image_raw` | `sensor_msgs/msg/Image` | 相机发布原图；扫码时订阅最新画面 |
| `/vision/scan` | `std_msgs/msg/Empty` | 总控在扫码位置发一次 |
| `/vision/qr_text` | `std_msgs/msg/String` | 证据保存成功后，返回完整原文 |
| `/vision/status` | `std_msgs/msg/String`（JSON） | `SCANNING`、`SUCCEEDED`、`TIMEOUT`、`ERROR`；成功含 `text`、`center_px`、`corners_px`、图像尺寸、帧时间和文件路径，失败含原因 |

总控先订阅结果再触发，一次只等待一个请求。用 `START` 启动比赛计时，用雷达到达货架区域，扫码核对预期货架后再对准、举升、运输。像素坐标以原图左上为原点，横向居中误差可用 `center_px[0] - width / 2`；距离和举升时机由整车总控确认。

作业需要六份现场解码截图：`START`、`RACKA_XXXX`、`RACKB_XXXX`、`RACKC_XXXX`、`RACKD_XXXX`、`END`。四位后缀按现场原文保存，接受大小写英文字母和数字。画面里同时读到多个作业码时，节点继续等单个目标。模拟图片用于软件自检，提交时选本组机器人拍到的六张截图。

在终端 C 运行 `bash vision.sh results` 核对六类截图和原文。若使用独立比赛目录，运行 `bash vision.sh results ~/QR_scan_picture/results_game_01`。看到「已配对 6/6」后按打印的路径取图。同一货架出现多个不同后缀时，先核对哪份属于本组。

## 收到指令却没保存

看终端 B 的超时提示。**收到 0 帧**时，在终端 C 验证 ROS 图像链路：

```bash
source /opt/ros/jazzy/setup.bash
ros2 topic echo /camera/image_raw sensor_msgs/msg/Image --qos-reliability best_effort --field width --once --timeout 10
```

输出 `1280` 表示收到实帧。**收到过画面却超时**时，打开结果目录下的 `diagnostics/last_timeout.png`。这是该次扫码从 ROS 收到的最后一帧，下次有画面的超时会更新它。若画面逆光或失焦，先避开直射顶灯，照亮码面，让镜头平视并留出完整白边。调整后重新触发。若提示保存失败，按终端 B 打印的路径检查剩余空间和写权限。

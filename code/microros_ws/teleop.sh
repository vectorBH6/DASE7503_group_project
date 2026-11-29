#!/usr/bin/env bash
# 在树莓派的交互终端运行：bash ~/microros_ws/teleop.sh [ESP32 串口]
set -eo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

fail() { echo "$*" >&2; exit 1; }
usage() { echo '用法：bash teleop.sh [ESP32 串口，例如 /dev/ttyUSB0]'; }
if [[ ${1:-} == -h || ${1:-} == --help ]]; then usage; exit 0; fi
(( $# <= 1 )) || { usage >&2; exit 2; }
[[ -t 0 ]] || fail '键盘遥控需要交互终端。通过 SSH 直接运行命令时请加 -t。'

port=${1:-}
if [[ -z $port ]]; then
    shopt -s nullglob
    ports=(/dev/ttyUSB* /dev/ttyACM*)
    (( ${#ports[@]} == 1 )) || fail "请接好 ESP32 并指定其串口，例如 bash teleop.sh /dev/ttyUSB0（检测到：${ports[*]:-无}）。"
    port=${ports[0]}
fi
[[ -c $port ]] || fail "找不到串口设备 $port"
if [[ ! -r $port || ! -w $port ]]; then
    [[ $(readlink -f -- "$port") =~ ^/dev/tty(USB|ACM)[0-9]+$ ]] || fail "请检查 $port 的串口权限。"
    command -v setfacl >/dev/null || fail '请先执行 sudo apt install acl，或按 README.md 配置 dialout 权限。'
    echo "为当前用户授予 $port 的读写权限，可能需要输入 sudo 密码。"
    sudo setfacl -m "u:$(id -u):rw" -- "$port"
    [[ -r $port && -w $port ]] || fail "仍无法读写 $port"
fi

[[ -r /opt/ros/jazzy/setup.bash ]] || fail '缺少 ROS 2 Jazzy，请按 README.md 安装。'
[[ -r install/local_setup.bash ]] || fail '缺少 install/local_setup.bash，请先按 README.md 编译工作区。'
source /opt/ros/jazzy/setup.bash
source install/local_setup.bash
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
vision="$HOME/QR_scan_picture/vision.sh"
[[ -f $vision ]] || vision=../QR_scan_picture/vision.sh
[[ -f $vision ]] || fail '找不到 ~/QR_scan_picture/vision.sh，请先部署扫码程序。'

mkdir -p log/teleop
exec 9>log/teleop/session.lock
flock -n 9 || fail '一键遥控已在另一个终端运行。'
children=()
cleanup() {
    local pid
    for pid in "${children[@]}"; do kill -TERM -- "-$pid" 2>/dev/null || :; done
    wait || :
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP

chassis_ready() {
    ros2 topic echo /chassis/status chassis_interfaces/msg/ChassisStatus --once \
        --qos-reliability best_effort --field action_state --timeout "$1" | grep -Ex '[0-9]+' >/dev/null
}
if chassis_ready 2; then
    # 同一 ROS 域也可能收到另一台车的状态。复用前核对本机串口。
    agent_on_port=false
    for pid in $(fuser "$port" 2>/dev/null); do
        if [[ $(cat "/proc/$pid/comm" 2>/dev/null) == micro_ros_agent ]]; then
            agent_on_port=true
            break
        fi
    done
    [[ $agent_on_port == true ]] || fail "已收到 /chassis/status，但无法确认本机 Agent 使用 $port，请核对端口和已有 Agent。"
    echo "已收到 /chassis/status，复用 $port 上的 Agent。"
else
    if command -v fuser >/dev/null && fuser -s "$port"; then fail "$port 正被占用，且未收到底盘状态。"; fi
    echo "正在启动串口 Agent（$port，115200）。若上次曾断线，请按 ESP32 的 EN/RESET。"
    setsid ros2 run micro_ros_agent micro_ros_agent serial --dev "$port" -b 115200 \
        </dev/null >log/teleop/agent.log 2>&1 9>&- &
    children+=("$!")
    chassis_ready 30 || fail "等待底盘状态超时，请检查 $port 和 $PWD/log/teleop/agent.log。"
fi

echo '请保持小车静止 2 秒，随后开启 IMU 航向校正。'
sleep 2
/usr/bin/python3 exmaple/esp32_control.py imu on

scanner_ready() {
    ros2 node info /qr_scan --no-daemon --spin-time 1 2>/dev/null | grep -E '^[[:space:]]+/vision/scan: std_msgs/msg/Empty$' >/dev/null
}
if scanner_ready; then
    echo '复用已就绪的扫码节点 /qr_scan。'
else
    echo '正在启动扫码节点。'
    setsid bash "$vision" scan </dev/null >log/teleop/scan.log 2>&1 9>&- &
    scan_pid=$!
    children+=("$scan_pid")
    deadline=$((SECONDS + 15))
    until scanner_ready; do
        kill -0 "$scan_pid" 2>/dev/null && (( SECONDS < deadline )) || fail "扫码节点未就绪，请查看 $PWD/log/teleop/scan.log。"
        sleep 0.3
    done
fi

echo '扫码节点已就绪，正在启动键盘遥控。'
/usr/bin/python3 exmaple/keyboard_lift_scan.py 9>&-

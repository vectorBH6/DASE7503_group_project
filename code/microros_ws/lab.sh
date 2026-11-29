#!/usr/bin/env bash
# 树莓派实验入口。模拟也可在开发电脑上运行。
set -eo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

usage() {
    echo '用法: bash lab.sh {run [--auto] [架号组合] [串口] | sim [ABCD] | up [串口|camera] | photos | range [纸码原文] | photo-fit 照片目录 [角点.json] | measure | offset | dock [B] | pickup [A]}'
}
fail() { echo "$*" >&2; exit 1; }
mode=${1:-help}
if (( $# )); then shift; fi
case "$mode" in
    help|-h|--help) usage; exit 0 ;;
    run)
        prompt=(--prompt-offset)
        if [[ ${1:-} == --auto ]]; then prompt=(); shift; fi
        racks=ABCD
        if (( $# )) && [[ $1 != /dev/* ]]; then racks=${1^^}; shift; fi
        [[ $racks =~ ^[ABCD]{1,4}$ ]] || fail '架号应当是 A/B/C/D'
        for rack in A B C D; do
            [[ $racks != *"$rack"*"$rack"* ]] || fail "重复的架号 $rack"
        done
        (( $# <= 1 )) && [[ -z ${1:-} || $1 == /dev/* ]] || { usage >&2; exit 2; } ;;
    up|dock|pickup|sim|range) (( $# <= 1 )) || { usage >&2; exit 2; } ;;
    photos|measure|offset) (( $# == 0 )) || { usage >&2; exit 2; } ;;
    photo-fit) (( $# >= 1 && $# <= 2 )) || { usage >&2; exit 2; } ;;
    *) usage >&2; exit 2 ;;
esac

mission=(/usr/bin/python3 exmaple/rack_mission.py)
range=(/usr/bin/python3 exmaple/qr_distance.py)
if [[ $mode == sim ]]; then
    exec "${mission[@]}" simulate --config field.json --no-lidar --racks "${1:-ABCD}"
fi
if [[ $mode == photo-fit ]]; then
    corners=()
    if (( $# == 2 )); then corners=(--corners "$2"); fi
    exec /usr/bin/python3 exmaple/qr_photo_fit.py "$1" --config field.json "${corners[@]}"
fi
[[ -r /opt/ros/jazzy/setup.bash ]] || fail '找不到 ROS Jazzy，请先按 README.md 安装。'
source /opt/ros/jazzy/setup.bash
if [[ -r install/local_setup.bash ]]; then
    source install/local_setup.bash
elif [[ $mode == dock || $mode == pickup || $mode == run || ( $mode == up && ${1:-} != camera ) ]]; then
    fail '找不到底盘工作区 install/，请按 README.md 编译。'
fi
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp

case "$mode" in
    photos) exec /usr/bin/python3 exmaple/qr_photo_capture.py --config field.json ;;
    range)
        paper=()
        if (( $# )); then paper=(--text "$1"); fi
        exec "${range[@]}" calibrate --config field.json --web "${paper[@]}" ;;
    measure) exec "${range[@]}" measure --once --config field.json ;;
    offset)
        read -rp '沿架子中心线，还需前进多少 cm 到举升位？ ' remaining_cm
        exec "${mission[@]}" calibrate-dock --config field.json --save-shared --remaining-cm "$remaining_cm" ;;
    dock) exec /usr/bin/python3 exmaple/rack_qr_scan.py run --config field.json --no-lidar --target "${1:-B}" ;;
    pickup) exec /usr/bin/python3 exmaple/rack_qr_scan.py run --config field.json --no-lidar --pickup --target "${1:-A}" ;;
esac

# A topic can exist before its first message. Reuse a publisher only after data arrives.
sample() {
    local output
    output=$(ros2 topic echo "$1" "$2" --qos-reliability best_effort --field "$3" --once --timeout "$4") &&
        grep -Eq '^[0-9]+$' <<< "$output"
}
published() { ros2 topic info "$1" 2>/dev/null | grep -Eq '^Publisher count: [1-9][0-9]*$'; }
topic_config=$(/usr/bin/python3 -c 'import json
with open("field.json") as f:
    vision = json.load(f).get("vision", {})
print(vision.get("image_topic", "/camera/image_raw"), vision.get("info_topic", "/camera/camera_info"))')
read -r image_topic info_topic <<< "$topic_config"
camera_args=("$image_topic" sensor_msgs/msg/Image header.stamp.sec)
chassis_args=(/chassis/status chassis_interfaces/msg/ChassisStatus action_state)
children=()
mission_pid=
cleanup() {
    local child
    if [[ -n $mission_pid ]]; then
        kill -TERM "$mission_pid" 2>/dev/null || :
        wait "$mission_pid" 2>/dev/null || :
    fi
    for child in "${children[@]}"; do kill -TERM -- "-$child" 2>/dev/null || :; done
    wait || :
}
# Give each launched ROS process and its children their own process group.
set -m
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM HUP
mkdir -p mission_runs
if [[ $mode == run ]]; then
    exec 8>mission_runs/.lab-run.lock
    flock -n 8 || fail '已有全程任务在运行。'
fi
exec 9>mission_runs/.lab-start.lock
flock -w 40 9 || fail '另一个终端正在启动设备。'
if [[ ${1:-} != camera ]] && ! sample "${chassis_args[@]}" 2; then
    published /chassis/status && fail '底盘已上线但没有状态，请检查原 Agent 和 ESP32。'
    port=${1:-}
    if [[ -z $port ]]; then
        shopt -s nullglob
        ports=(/dev/ttyUSB* /dev/ttyACM*)
        (( ${#ports[@]} == 1 )) || fail "请指定 ESP32 串口：bash lab.sh $mode /dev/ttyUSB0（检测到 ${ports[*]:-无}）"
        port=${ports[0]}
    fi
    [[ -c $port && -r $port && -w $port ]] || fail "无法读写串口 $port，请检查连接和 dialout 权限。"
    if command -v fuser >/dev/null && fuser -s "$port"; then fail "$port 正被占用，请检查原 Agent。"; fi
    ros2 run micro_ros_agent micro_ros_agent serial --dev "$port" -b 115200 8>&- >mission_runs/agent.log 2>&1 &
    children+=("$!")
    sample "${chassis_args[@]}" 10 || fail '底盘无反馈，请检查串口及 mission_runs/agent.log。'
fi
if ! sample "${camera_args[@]}" 2; then
    published "$image_topic" && fail '相机已有发布者但没有新图，请检查原相机进程。'
    camera_script=../QR_scan_picture/vision.sh
    [[ -f $camera_script ]] || camera_script=~/QR_scan_picture/vision.sh
    [[ -f $camera_script ]] || fail '缺少 ~/QR_scan_picture/vision.sh，请按相机 README 安装。'
    remap=()
    if [[ $image_topic != /camera/image_raw ]]; then remap=(-r "/camera/image_raw:=$image_topic"); fi
    if [[ $info_topic != /camera/camera_info ]]; then remap+=(-r "/camera/camera_info:=$info_topic"); fi
    bash "$camera_script" camera "${remap[@]}" 8>&- >mission_runs/camera.log 2>&1 &
    children+=("$!")
    sample "${camera_args[@]}" 12 || fail "未收到 $image_topic 新图，请看 mission_runs/camera.log。"
fi
flock -u 9
exec 9>&-
if [[ ${1:-} == camera ]]; then echo '相机就绪。'; else echo '底盘、相机就绪。'; fi
if [[ $mode == run ]]; then
    # Keep the mission in the terminal's foreground process group. Explicitly
    # pass stdin so an SSH terminal can supply offsets while this shell waits.
    set +m
    "${mission[@]}" run --config field.json --no-lidar --web --racks "$racks" "${prompt[@]}" <&0 &
    mission_pid=$!
    status=0
    wait "$mission_pid" || status=$?
    mission_pid=
    exit "$status"
fi
if (( ${#children[@]} )); then
    echo '保持此终端开启。'
    wait -n "${children[@]}" || :
    fail '设备进程退出，请查看 mission_runs 中对应的 agent.log 或 camera.log。'
fi

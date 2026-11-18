#!/usr/bin/env bash
# 从任意工作目录启动，使用 ROS Jazzy 的系统 Python。
set -eo pipefail
vision_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
scanner="$vision_dir/DASE7503_QR_Vision_single"
workspace="$vision_dir/camera_ws"
native="$vision_dir/DASE7503_QR_Camera/.native"
action="${1:-help}"
if (( $# )); then shift; fi

case "$action" in
  setup)
    exec bash "$vision_dir/setup_camera.sh" "$@" ;;
  photo)
    exec /usr/bin/python3 "$scanner/qr_reader.py" "$@" ;;
  results)
    exec /usr/bin/python3 "$scanner/qr_reader.py" --results "${1:-$scanner/results}" ;;
  camera|scan|once)
    source /opt/ros/jazzy/setup.bash ;;
  *)
    echo '用法: bash vision.sh {setup|camera|scan|once|photo 照片路径|results [结果目录]}' >&2
    exit 2 ;;
esac

case "$action" in
  camera)
    if [[ ! -f "$workspace/install/local_setup.bash" || ! -f "$native/lib/pkgconfig/libcamera.pc" ]]; then
        echo '请先在树莓派运行 bash vision.sh setup。' >&2
        exit 1
    fi
    source "$workspace/install/local_setup.bash"
    export LD_LIBRARY_PATH="$native/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    export LIBCAMERA_IPA_MODULE_PATH="$native/lib/libcamera/ipa"
    export LIBCAMERA_IPA_CONFIG_PATH="$native/share/libcamera/ipa"
    exec ros2 run camera_ros camera_node --ros-args -r __node:=camera \
      -p camera:=0 -p width:=1280 -p height:=720 -p format:=RGB888 -p AfMode:=2 "$@" ;;
  scan)
    exec /usr/bin/python3 "$scanner/scan_node.py" "$@" ;;
  once)
    if ! timeout 12 ros2 topic pub --once -w 1 /vision/scan std_msgs/msg/Empty '{}'; then
        echo '发送失败或等待订阅超时，请检查扫码节点和 ROS_DOMAIN_ID。' >&2
        exit 1
    fi
    echo '扫码指令已发出，请在扫码终端查看本次结果。' ;;
esac

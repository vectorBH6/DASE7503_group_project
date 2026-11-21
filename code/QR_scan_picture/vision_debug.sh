#!/usr/bin/env bash
# 一次调试创建一个目录，并启动相机、扫码和界面；不改动原有节点。
set -eo pipefail
vision_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
camera_args=()
if [[ "${1:-}" == "--low-res" && $# -eq 1 ]]; then
    camera_args=(-p width:=640 -p height:=360)
elif (( $# != 0 )); then
    echo '用法：bash vision_debug.sh [--low-res]' >&2
    exit 2
fi

for required in "$vision_dir/vision.sh" "$vision_dir/vision_view.py" /opt/ros/jazzy/setup.bash; do
    if [[ ! -f "$required" ]]; then
        echo "缺少文件：$required" >&2
        exit 1
    fi
done
source /opt/ros/jazzy/setup.bash
export PYTHONUNBUFFERED=1

mkdir -p "$vision_dir/debug_runs"
run_dir="$(mktemp -d "$vision_dir/debug_runs/$(date +%Y%m%d_%H%M%S)_XXXXXX")"
mkdir -p "$run_dir/results"
children=()
cleanup() {
    trap - EXIT INT TERM
    for pid in "${children[@]}"; do kill -TERM "$pid" 2>/dev/null || true; done
    for pid in "${children[@]}"; do wait "$pid" 2>/dev/null || true; done
    echo "调试已停止。文件保存在：$run_dir"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo '请确认先前手动启动的 camera、scan 和 vision_view 已停止，避免重复节点或端口占用。'
echo "本次调试目录：$run_dir"
bash "$vision_dir/vision.sh" camera "${camera_args[@]}" >"$run_dir/camera.log" 2>&1 &
children+=("$!")
bash "$vision_dir/vision.sh" scan --ros-args -p "output_dir:=$run_dir/results" >"$run_dir/scan.log" 2>&1 &
children+=("$!")
/usr/bin/python3 "$vision_dir/vision_view.py" >"$run_dir/view.log" 2>&1 &
children+=("$!")
echo '已启动三个程序；请建立 SSH 端口转发并打开浏览器。按 Ctrl+C 停止。'
echo "日志：$run_dir/camera.log、scan.log、view.log"
while true; do
    for i in "${!children[@]}"; do
        if ! kill -0 "${children[$i]}" 2>/dev/null; then
            names=(camera scan view)
            echo "${names[$i]} 已退出，请检查 $run_dir/${names[$i]}.log" >&2
            exit 1
        fi
    done
    sleep 1
done

#!/usr/bin/env bash
# 首次在 Pi 5 / Ubuntu 24.04 ARM64 上执行，安装到视觉目录内。
set -eo pipefail
vision_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cam_dir="$vision_dir/DASE7503_QR_Camera"
native="$cam_dir/.native"
src="$cam_dir/.build/libcamera"
workspace="$vision_dir/camera_ws"

if [[ "$(uname -m)" != aarch64 || ! -f /opt/ros/jazzy/setup.bash ]]; then
    echo '请在已安装 ROS 2 Jazzy 的 ARM64 树莓派上运行。' >&2
    exit 1
fi
source /opt/ros/jazzy/setup.bash
sudo apt-get update
sudo apt-get install -y python3-opencv python3-zxing-cpp ros-jazzy-cv-bridge \
    python3-rosdep python3-colcon-common-extensions git cmake build-essential pkg-config
export PKG_CONFIG_PATH="$native/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
export LD_LIBRARY_PATH="$native/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

if [[ ! -x "$native/bin/cam" || ! -f "$native/lib/pkgconfig/libcamera.pc" || ! -s "$native/lib/libcamera/ipa/ipa_rpi_pisp.so" ]]; then
    sudo apt-get install -y meson ninja-build libboost-dev libgnutls28-dev openssl \
        libtiff-dev libyaml-dev libevent-dev libudev-dev nlohmann-json3-dev \
        python3-yaml python3-ply python3-jinja2
    mkdir -p "$cam_dir/.build"
    if [[ ! -d "$src" ]]; then
        git clone --depth 1 --branch v0.5.2+rpt20250903 https://github.com/raspberrypi/libcamera.git "$src"
    fi
    if [[ "$(git -C "$src" rev-parse HEAD)" != bfd68f786964636b09f8122e6c09c230367390e7 ]]; then
        echo "请核对 $src 的版本，项目使用 v0.5.2+rpt20250903。" >&2
        exit 1
    fi
    meson setup "$src/build" "$src" --prefix="$native" --libdir=lib --buildtype=release \
      --force-fallback-for=libpisp -Dpipelines=rpi/pisp -Dipas=rpi/pisp \
      -Dcam=enabled -Dgstreamer=disabled -Dpycamera=disabled -Dqcam=disabled -Ddocumentation=disabled
    ninja -C "$src/build" -j 2
    meson install -C "$src/build"
fi
if [[ "$(pkg-config --variable=prefix libcamera)" != "$native" ]]; then
    echo "找不到当前目录的 libcamera，请核对 $native/lib/pkgconfig/libcamera.pc 中的 prefix。" >&2
    exit 1
fi

mkdir -p "$workspace/src"
if [[ ! -d "$workspace/src/camera_ros" ]]; then
    git clone --depth 1 --branch 0.5.2 https://github.com/christianrauch/camera_ros.git "$workspace/src/camera_ros"
fi
if [[ ! -e /etc/ros/rosdep/sources.list.d/20-default.list ]]; then
    sudo rosdep init
fi
rosdep update --rosdistro jazzy
cd "$workspace"
rosdep install --from-paths src/camera_ros --ignore-src -y --rosdistro jazzy --skip-keys=libcamera
CMAKE_BUILD_PARALLEL_LEVEL=2 colcon build --base-paths src/camera_ros --packages-select camera_ros \
    --executor sequential --cmake-args -DBUILD_TESTING=OFF
source install/local_setup.bash
ros2 pkg prefix camera_ros
/usr/bin/python3 -c 'import cv2, zxingcpp, cv_bridge; print("扫码依赖已就绪")'

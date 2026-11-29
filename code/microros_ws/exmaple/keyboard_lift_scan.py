#!/usr/bin/env python3
"""看实时相机画面遥控底盘，按 j/k 操作举升舵机，按 n 识别二维码。"""

import argparse
import json
import os
import signal
import subprocess
import sys
import threading
import time
import webbrowser
from contextlib import contextmanager
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from uuid import uuid4

from chassis_interfaces.msg import ServoCommand, ServoStatus
from rclpy.utilities import remove_ros_args
from std_msgs.msg import Empty, String

from keyboard_teleop import KEY_LEASE_S, KeyboardTeleop, main as run_keyboard


LIFT_UP_ANGLE_DEG = 0      # j 举升
LIFT_DOWN_ANGLE_DEG = 145  # k 放下
LIFT_SPEED_DEG_S = 50.0    # 举升和放下共用的舵机限速（°/s）
PREVIEW_URL = "http://127.0.0.1:8765/?teleop"


def preview_running():
    connection = HTTPConnection("127.0.0.1", 8765, timeout=0.5)
    try:
        connection.request("GET", "/status")
        response = connection.getresponse()
        return response.status == 200 and "camera_ok" in json.loads(response.read(8192))
    except (OSError, HTTPException, ValueError, TypeError):
        return False
    finally:
        connection.close()


def open_local_preview(stopping):
    for _ in range(30):
        if stopping.is_set():
            return
        if preview_running():
            webbrowser.open(PREVIEW_URL)
            return
        stopping.wait(0.25)


@contextmanager
def camera_preview(key_events):
    viewer = Path(__file__).resolve().parents[2] / "QR_scan_picture" / "vision_view.py"
    process = None
    stopping = threading.Event()
    try:
        if not preview_running():
            if viewer.is_file():
                try:
                    process = subprocess.Popen(
                        [sys.executable, "-u", str(viewer), "--lift-scan"],
                        stdin=subprocess.DEVNULL, start_new_session=True)
                except OSError as exc:
                    print(f"相机预览启动失败：{exc}", flush=True)
            else:
                print(f"缺少相机预览脚本，请将 vision_view.py 同步到 {viewer}", flush=True)
        if not key_events:
            print(f"相机预览地址 {PREVIEW_URL}，请在此终端按键遥控。", flush=True)
            if os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
                threading.Thread(target=open_local_preview, args=(stopping,), daemon=True).start()
        yield
    finally:
        stopping.set()
        if process is not None and process.poll() is None:
            process.send_signal(signal.SIGINT)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


class LiftScanTeleop(KeyboardTeleop):
    strafe_keys = ("a", "d")
    turn_keys = ("q", "e")

    def __init__(self, servo_id, up_angle, down_angle, servo_speed):
        super().__init__("esp32_keyboard_lift_scan")
        self.servo_id = servo_id
        self.up_angle = up_angle
        self.down_angle = down_angle
        self.servo_speed = servo_speed
        self.servo_pub = self.create_publisher(ServoCommand, "/servo/command", 10)
        self.servo_status_sub = self.create_subscription(
            ServoStatus, "/servo/status", self._on_servo_status, 10)
        self.scan_pub = self.create_publisher(Empty, "/vision/scan", 10)
        self.create_subscription(String, "/vision/status", self._on_scan_status, 10)
        self.last_action_key = None
        self.last_action_at = 0.0
        self.pending_servo_requests = {}
        self.next_servo_request_id = uuid4().int % 0xFFFFFFFF + 1
        self.create_timer(0.5, self._check_servo_reply)

    def print_help(self):
        super().print_help()
        print(f"j 升至 {self.up_angle}°，k 降至 {self.down_angle}°"
              f"（S{self.servo_id}，限速 {self.servo_speed:g}°/s），n 识别一次二维码", flush=True)

    def press(self, key, now):
        if key not in ("j", "k", "n"):
            self.last_action_key = None
            return super().press(key, now)

        # A terminal sends repeated characters while a key is held.
        repeated = key == self.last_action_key and now - self.last_action_at < KEY_LEASE_S
        self.last_action_key, self.last_action_at = key, now
        if repeated:
            return
        if key == "n":
            if self.scan_pub.get_subscription_count() == 0:
                print("未发现扫码节点，请运行 bash ~/QR_scan_picture/vision.sh scan 并检查 ROS_DOMAIN_ID", flush=True)
                return
            self.scan_pub.publish(Empty())
            print("已请求识别二维码", flush=True)
        else:
            self._set_lift(self.up_angle if key == "j" else self.down_angle, now)

    def _set_lift(self, angle, now):
        if self.motion_blocked():
            print("当前底盘状态禁止发送举升指令", flush=True)
            return
        if self.servo_pub.get_subscription_count() == 0:
            print("未发现舵机指令订阅者，请检查 ESP32 连接", flush=True)
            return
        if self.servo_status_sub.get_publisher_count() == 0:
            print("尚未连接 /servo/status，本次舵机指令未发送，请稍后重新按键", flush=True)
            return
        request_id = self.next_servo_request_id
        self.next_servo_request_id = request_id % 0xFFFFFFFF + 1
        self.servo_pub.publish(ServoCommand(request_id=request_id, servo_id=self.servo_id,
                                           angle_deg=angle, speed_deg_s=self.servo_speed))
        self.pending_servo_requests[request_id] = (angle, now + 5.0)
        print(f"已发送 S{self.servo_id} 目标 {angle}°，请求号 {request_id}", flush=True)

    def release(self, key):
        if key is None or key == self.last_action_key:
            self.last_action_key = None
        super().release(key)

    def _on_servo_status(self, msg):
        if msg.servo_id != self.servo_id or msg.request_id not in self.pending_servo_requests:
            return
        del self.pending_servo_requests[msg.request_id]
        if msg.accepted:
            print(f"S{msg.servo_id} 已接受目标 {msg.angle_deg}°，请求号 {msg.request_id}", flush=True)
        else:
            print(f"S{msg.servo_id} 拒绝目标 {msg.angle_deg}°，请求号 {msg.request_id}，"
                  f"错误码 {msg.error_code}", flush=True)

    def _check_servo_reply(self):
        now = time.monotonic()
        for request_id, (angle, deadline) in list(self.pending_servo_requests.items()):
            if now >= deadline:
                del self.pending_servo_requests[request_id]
                print(f"S{self.servo_id} 目标 {angle}°，请求号 {request_id}："
                      "等待 /servo/status 超时，是否执行未知", flush=True)

    def _on_scan_status(self, msg):
        try:
            event = json.loads(msg.data)
        except ValueError:
            return
        if not isinstance(event, dict):
            return
        state = event.get("state")
        if state == "SCANNING":
            print("扫码节点开始识别", flush=True)
        elif state == "SUCCEEDED":
            print(f"识别成功 {event.get('text', '')}  截图 {event.get('screenshot', '')}", flush=True)
        elif state in ("TIMEOUT", "ERROR"):
            label = "识别超时" if state == "TIMEOUT" else "识别出错"
            print(f"{label}，{event.get('reason', '')}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--key-events", action="store_true", help="从 SSH 标准输入读取按下和松开事件")
    parser.add_argument("--servo-id", type=int, default=2, choices=(1, 2), help="舵机接口，默认 S%(default)s")
    parser.add_argument("--up-angle", type=int, default=LIFT_UP_ANGLE_DEG,
                        help="j 的目标角度，默认 %(default)s°")
    parser.add_argument("--down-angle", type=int, default=LIFT_DOWN_ANGLE_DEG,
                        help="k 的目标角度，默认 %(default)s°")
    parser.add_argument("--servo-speed", type=float, default=LIFT_SPEED_DEG_S,
                        help="舵机限速，默认 %(default)g°/s")
    args = parser.parse_args(remove_ros_args()[1:])
    if not (0 <= args.up_angle <= 180 and 0 <= args.down_angle <= 180):
        parser.error("舵机目标角度须在 0～180° 之间")
    if not 1.0 <= args.servo_speed <= 180.0:
        parser.error("舵机限速须在 1～180°/s 之间")
    with camera_preview(args.key_events):
        run_keyboard(LiftScanTeleop, **vars(args))


if __name__ == "__main__":
    main()

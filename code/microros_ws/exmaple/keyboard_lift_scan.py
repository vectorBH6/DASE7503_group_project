#!/usr/bin/env python3
"""用原键盘遥控底盘，按 j/k 操作举升舵机，按 n 识别二维码。"""

import argparse
import json
import time
from uuid import uuid4

from chassis_interfaces.msg import ServoCommand, ServoStatus
from rclpy.utilities import remove_ros_args
from std_msgs.msg import Empty, String

from keyboard_teleop import KEY_LEASE_S, KeyboardTeleop, main as run_keyboard


LIFT_UP_ANGLE_DEG = 130   # j 举升，目标角度（0～180°）
LIFT_DOWN_ANGLE_DEG = 30  # k 放下，目标角度（0～180°）


class LiftScanTeleop(KeyboardTeleop):
    def __init__(self, servo_id, up_angle, down_angle, servo_speed):
        super().__init__("esp32_keyboard_lift_scan")
        self.servo_id = servo_id
        self.up_angle = up_angle
        self.down_angle = down_angle
        self.servo_speed = servo_speed
        self.servo_pub = self.create_publisher(ServoCommand, "/servo/command", 10)
        self.create_subscription(ServoStatus, "/servo/status", self._on_servo_status, 10)
        self.scan_pub = self.create_publisher(Empty, "/vision/scan", 10)
        self.create_subscription(String, "/vision/status", self._on_scan_status, 10)
        self.last_action_key = None
        self.last_action_at = 0.0
        self.pending_servo_request = None
        self.servo_deadline = 0.0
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
        request_id = uuid4().int % 0xFFFFFFFF + 1
        self.servo_pub.publish(ServoCommand(request_id=request_id, servo_id=self.servo_id,
                                           angle_deg=angle, speed_deg_s=self.servo_speed))
        self.pending_servo_request = request_id
        self.servo_deadline = now + 5.0
        print(f"已发送 S{self.servo_id} 目标 {angle}°", flush=True)

    def _on_servo_status(self, msg):
        if msg.servo_id != self.servo_id or msg.request_id != self.pending_servo_request:
            return
        self.pending_servo_request = None
        if msg.accepted:
            print(f"S{msg.servo_id} 已接受目标 {msg.angle_deg}°", flush=True)
        else:
            print(f"S{msg.servo_id} 拒绝目标 {msg.angle_deg}°，错误码 {msg.error_code}", flush=True)

    def _check_servo_reply(self):
        if self.pending_servo_request is not None and time.monotonic() >= self.servo_deadline:
            self.pending_servo_request = None
            print("等待 /servo/status 超时，请核对舵机状态", flush=True)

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
    parser.add_argument("--servo-id", type=int, default=1, choices=(1, 2), help="舵机接口，默认 S1")
    parser.add_argument("--up-angle", type=int, default=LIFT_UP_ANGLE_DEG,
                        help="j 的目标角度，默认 %(default)s°")
    parser.add_argument("--down-angle", type=int, default=LIFT_DOWN_ANGLE_DEG,
                        help="k 的目标角度，默认 %(default)s°")
    parser.add_argument("--servo-speed", type=float, default=20.0, help="舵机限速，默认 20°/s")
    args = parser.parse_args(remove_ros_args()[1:])
    if not (0 <= args.up_angle <= 180 and 0 <= args.down_angle <= 180):
        parser.error("舵机目标角度须在 0～180° 之间")
    if not 1.0 <= args.servo_speed <= 180.0:
        parser.error("舵机限速须在 1～180°/s 之间")
    run_keyboard(LiftScanTeleop, **vars(args))


if __name__ == "__main__":
    main()

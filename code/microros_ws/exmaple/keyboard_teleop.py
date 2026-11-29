#!/usr/bin/env python3
"""Terminal keyboard teleop for the existing ESP32 /cmd_vel ROS interface."""

import argparse
import math
import os
import secrets
import select
import sys
import termios
import time
import tty
from contextlib import contextmanager, nullcontext

import rclpy
from rclpy.node import Node
from rclpy.utilities import remove_ros_args

from chassis_interfaces.msg import ChassisStatus
from geometry_msgs.msg import Twist
from std_msgs.msg import Bool


PUBLISH_PERIOD_S = 0.01  # Refresh active motion at 100 Hz; the ESP32 lease is 500 ms.
STOP_MESSAGES = 3  # Repeat a stop briefly on the serial link, then leave it idle.
KEY_LEASE_S = 0.7  # Debounce for the lift/scan script's one-shot action keys.
MOTION_TAP_S = 0.08
MOTION_REPEAT_S = 0.12  # Grace between repeated characters in an ordinary terminal.
STATUS_TIMEOUT_S = 1.5
LINEAR_MIN_CM_S = 0
LINEAR_MAX_CM_S = 100
TURN_MIN_DEG_S = 0
TURN_MAX_RAD_S = 3.14
TURN_MAX_DEG_S = round(math.degrees(TURN_MAX_RAD_S))
TURN_STEP_DEG_S = 5
STRAFE_KEYS = ("q", "e")
TURN_KEYS = ("a", "d")


def make_twist(direction, linear_cm_s, turn_deg_s, *, strafe_keys=STRAFE_KEYS, turn_keys=TURN_KEYS):
    command = Twist()
    linear_m_s = linear_cm_s / 100.0
    turn_rad_s = min(math.radians(turn_deg_s), TURN_MAX_RAD_S)
    if direction == "w":
        command.linear.x = linear_m_s
    elif direction == "s":
        command.linear.x = -linear_m_s
    elif direction == turn_keys[0]:
        command.angular.z = turn_rad_s
    elif direction == turn_keys[1]:
        command.angular.z = -turn_rad_s
    elif direction == strafe_keys[0]:
        command.linear.y = linear_m_s
    elif direction == strafe_keys[1]:
        command.linear.y = -linear_m_s
    return command


@contextmanager
def keyboard_input():
    if not sys.stdin.isatty():
        raise RuntimeError("需要交互式终端；不要通过管道运行键盘控制")
    fd = sys.stdin.fileno()
    original = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        yield fd
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, original)


def read_keys(fd):
    keys = []
    while select.select([fd], [], [], 0)[0]:
        data = os.read(fd, 64)
        if not data:
            raise RuntimeError("键盘终端已关闭")
        keys.extend(chr(byte) for byte in data)
    return keys


class KeyEventStream:
    """Read the workstation's press/release events from an SSH pipe."""

    HEARTBEAT_TIMEOUT_S = 0.2

    def __init__(self):
        self.down = set()
        self.begin_handshake(time.monotonic())

    def begin_handshake(self, now):
        self.token = secrets.token_hex(8)
        self.deadline = now + 10.0
        self.acknowledged = False
        self.live = False
        self.pending = b""
        self.down.clear()
        print(f"KEY_EVENTS_READY {self.token}", flush=True)

    def poll(self, fd, node, now):
        # Expire before reading: bytes queued under the old token cannot restart motion.
        if now >= self.deadline:
            if not self.live:
                raise RuntimeError("10 秒内未完成键盘握手，已停止遥控")
            node.release(None)
            print("超过 200 ms 未处理到键盘心跳，已发送零速度，等待重新连接。", flush=True)
            self.begin_handshake(now)
        if not select.select([fd], [], [], 0)[0]:
            return
        data = os.read(fd, 1024)
        if not data:
            raise RuntimeError("键盘连接已关闭")
        lines = (self.pending + data).split(b"\n")
        self.pending = lines.pop()
        if len(self.pending) > 32 or any(len(line) > 32 for line in lines):
            raise RuntimeError("键盘事件格式错误")
        for line in lines:
            line = line.removesuffix(b"\r")  # A Windows workstation can send CRLF over SSH.
            if not self.acknowledged:
                if line == ("=" + self.token).encode("ascii"):
                    self.acknowledged = True
                continue
            if line == b".":
                if not self.live:
                    print("键盘连接已就绪。请重新按下运动键，停车时可按 H 检查连接。", flush=True)
                self.live = True
                self.deadline = now + self.HEARTBEAT_TIMEOUT_S
                if node.direction is not None:
                    node.direction_until = self.deadline
                continue
            if not self.live:
                continue
            if line == b"!":
                self.down.clear()
                node.release(None)
                continue
            key = line[1:].decode("ascii", errors="replace")
            if key == "space":
                key = " "
            if len(key) != 1 or key not in "wasdqeghtyx zc?jkn" or line[:1] not in (b"+", b"-"):
                raise RuntimeError("键盘事件格式错误")
            if line.startswith(b"-"):
                self.down.discard(key)
                node.release(key)
            elif key not in self.down:
                self.down.add(key)
                node.press(key, now)
                if key == node.direction:
                    node.direction_until = self.deadline


class KeyboardTeleop(Node):
    strafe_keys = STRAFE_KEYS
    turn_keys = TURN_KEYS

    def __init__(self, node_name="esp32_keyboard_teleop"):
        super().__init__(node_name)
        self.velocity_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.estop_pub = self.create_publisher(Bool, "/chassis/estop", 10)
        self.create_subscription(ChassisStatus, "/chassis/status", self._on_status, 10)
        self.status = None
        self.status_at = 0.0
        self.direction = None
        self.direction_at = 0.0
        self.direction_until = 0.0
        self.stop_messages_left = STOP_MESSAGES
        self.linear_cm_s = 13
        self.turn_deg_s = 15
        self.local_estop = False
        self.awaiting_clear = False
        self.estop_sent_at = 0.0
        self.clear_sent_at = 0.0
        self.last_block_notice = 0.0

    def _on_status(self, message):
        self.status = message
        self.status_at = time.monotonic()
        if self.estop_sent_at and message.emergency_stopped:
            self.estop_sent_at = 0.0
            print("ESP32 已确认软件急停", flush=True)
        if self.awaiting_clear and not message.emergency_stopped and message.fault == 0:
            self.awaiting_clear = False
            self.clear_sent_at = 0.0
            self.local_estop = False
            print("急停已确认解除；请重新按方向键", flush=True)
        if (message.emergency_stopped or message.fault != 0 or
                message.action_state == ChassisStatus.ACTION_RUNNING):
            self.direction = None

    def wait_ready(self):
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.1)
            if (self.status is not None and
                    self.velocity_pub.get_subscription_count() > 0 and
                    self.estop_pub.get_subscription_count() > 0):
                return
        raise RuntimeError("未发现 ESP32 ROS 节点或状态；检查 Agent、串口和固件")

    def motion_blocked(self):
        status = self.status
        return (self.local_estop or status is None or status.emergency_stopped or
                status.fault != 0 or status.action_state == ChassisStatus.ACTION_RUNNING)

    def press(self, key, now):
        if key in "wasdqe":
            if self.motion_blocked():
                if now - self.last_block_notice >= 1.0:
                    print("当前急停／故障／定距动作中，键盘运动已禁止", flush=True)
                    self.last_block_notice = now
                return
            if key != self.direction:
                print(f"方向={key}", flush=True)
            repeat = key == self.direction and now < self.direction_at + MOTION_REPEAT_S
            lease_s = MOTION_REPEAT_S if repeat else MOTION_TAP_S
            self.direction = key
            self.direction_at = now
            self.direction_until = now + lease_s
        elif key == "g":
            self.linear_cm_s = min(LINEAR_MAX_CM_S, self.linear_cm_s + 1)
            print(f"平移速度={self.linear_cm_s} cm/s", flush=True)
        elif key == "h":
            self.linear_cm_s = max(LINEAR_MIN_CM_S, self.linear_cm_s - 1)
            print(f"平移速度={self.linear_cm_s} cm/s", flush=True)
        elif key == "t":
            self.turn_deg_s = min(TURN_MAX_DEG_S, self.turn_deg_s + TURN_STEP_DEG_S)
            print(f"旋转速度={self.turn_deg_s} °/s", flush=True)
        elif key == "y":
            self.turn_deg_s = max(TURN_MIN_DEG_S, self.turn_deg_s - TURN_STEP_DEG_S)
            print(f"旋转速度={self.turn_deg_s} °/s", flush=True)
        elif key in ("x", " "):
            self.direction = None
            self._send_stop_now()
            print("已发送零速度（不清零里程计）", flush=True)
        elif key == "z":
            self.direction = None
            if (self.local_estop and self.status is not None and
                    self.status.emergency_stopped and not self.awaiting_clear):
                return
            self.local_estop = True
            self.awaiting_clear = False
            self.clear_sent_at = 0.0
            if not self.estop_sent_at:
                self.estop_sent_at = now
            self._send_stop_now()
            self.estop_pub.publish(Bool(data=True))
            print("已发送软件急停；请核对 /chassis/status", flush=True)
        elif key == "c":
            self.direction = None
            if self.estop_sent_at:
                print("先等待 ESP32 确认急停", flush=True)
                return
            if self.awaiting_clear:
                return
            if self.status is not None and self.status.fault != 0:
                print("控制器故障不可用 c 解除；先检查硬件并重启", flush=True)
                return
            self.local_estop = True
            self.awaiting_clear = True
            self.clear_sent_at = now
            self.estop_pub.publish(Bool(data=False))
            print("已请求解除急停，等待 ESP32 状态确认", flush=True)
        elif key == "?":
            self.print_help()

    def publish_current(self, now):
        expired = self.direction is not None and now >= self.direction_until
        direction = None if expired or self.motion_blocked() else self.direction
        if direction is not None:
            self.velocity_pub.publish(make_twist(direction, self.linear_cm_s, self.turn_deg_s,
                                                 strafe_keys=self.strafe_keys, turn_keys=self.turn_keys))
            self.stop_messages_left = STOP_MESSAGES
        elif self.stop_messages_left:
            self.velocity_pub.publish(Twist())
            self.stop_messages_left -= 1
        # The tap has already stopped; remember its key briefly to recognize a repeat.
        if expired and now >= self.direction_at + MOTION_REPEAT_S:
            self.direction = None
            print("已自动发送零速度", flush=True)

    def _send_stop_now(self):
        self.velocity_pub.publish(Twist())
        self.stop_messages_left = STOP_MESSAGES - 1

    def release(self, key):
        if key is None or key == self.direction:
            self.direction = None
            self._send_stop_now()

    def stop(self):
        self.direction = None
        if rclpy.ok():
            for _ in range(STOP_MESSAGES):
                self.velocity_pub.publish(Twist())
                rclpy.spin_once(self, timeout_sec=0.02)

    def print_help(self):
        print(f"w/s 前进/后退，{'/'.join(self.strafe_keys)} 左/右平移，"
              f"{'/'.join(self.turn_keys)} 点按微转、长按持续左/右转；"
              "g/h 平移加/减速，t/y 旋转加/减速；"
              "x或空格 停止，z 急停，c 解除手动急停，? 帮助，Ctrl+C 退出", flush=True)


def main(node_class=KeyboardTeleop, *, key_events=False, **node_options):
    if not key_events and not sys.stdin.isatty():
        raise SystemExit("键盘控制需要交互式终端")
    # Let Python raise KeyboardInterrupt so the finally block can publish zero.
    rclpy.init(signal_handler_options=rclpy.SignalHandlerOptions.NO)
    node = node_class(**node_options)
    failure = None
    try:
        node.wait_ready()
        node.print_help()
        print(f"初始平移 {node.linear_cm_s} cm/s（{LINEAR_MIN_CM_S}～{LINEAR_MAX_CM_S}），"
              f"旋转 {node.turn_deg_s} °/s（{TURN_MIN_DEG_S}～{TURN_MAX_DEG_S}，"
              f"每档 {TURN_STEP_DEG_S} °/s）；请先架空四轮", flush=True)
        next_publish = time.monotonic()
        events = KeyEventStream() if key_events else None
        with (nullcontext(sys.stdin.fileno()) if key_events else keyboard_input()) as fd:
            while rclpy.ok():
                rclpy.spin_once(node, timeout_sec=0)
                now = time.monotonic()
                if now - node.status_at > STATUS_TIMEOUT_S:
                    raise RuntimeError("超过 1.5 秒未收到状态；停止键盘控制并检查 Agent")
                if node.estop_sent_at and now - node.estop_sent_at > 1.0:
                    raise RuntimeError("软件急停超过 1 秒未获确认；立即物理断电")
                if node.awaiting_clear and now - node.clear_sent_at > 1.0:
                    node.awaiting_clear = False
                    print("解除急停未获确认，继续禁止运动", flush=True)
                if events is not None:
                    events.poll(fd, node, now)
                else:
                    for key in read_keys(fd):
                        node.press(key, now)
                if now >= next_publish:
                    node.publish_current(now)
                    next_publish += PUBLISH_PERIOD_S
                    if next_publish <= now:
                        next_publish = now + PUBLISH_PERIOD_S
                select.select([fd], [], [], max(0.0, next_publish - time.monotonic()))
    except KeyboardInterrupt:
        print("退出键盘控制", flush=True)
    except RuntimeError as exc:
        failure = str(exc)
    finally:
        node.stop()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
    if failure is not None:
        raise SystemExit(f"键盘控制停止：{failure}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--key-events", action="store_true", help="从 SSH 标准输入读取按下和松开事件")
    main(**vars(parser.parse_args(remove_ros_args()[1:])))

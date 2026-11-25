#!/usr/bin/env python3
"""Small ROS 2 command client for the ESP32 chassis serial micro-ROS firmware."""

import argparse
import math
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

from chassis_interfaces.msg import ChassisStatus, RelativeMove, ServoCommand, ServoStatus
from geometry_msgs.msg import Twist
from std_msgs.msg import Bool, UInt32


VELOCITY_PERIOD_S = 0.01  # Target 100 Hz for continuous /cmd_vel only.


def request_id():
    return (time.time_ns() // 1_000_000) % 0xFFFFFFFF + 1


class ChassisClient(Node):
    def __init__(self, *, status_only=False):
        super().__init__("esp32_heading_watch" if status_only else "esp32_control_cli")
        self.chassis_status = None
        self.chassis_status_at = 0.0
        self.servo_status = None
        self.create_subscription(ChassisStatus, "/chassis/status", self._on_chassis,
                                 1 if status_only else 10)
        if status_only:
            return
        self.create_subscription(ServoStatus, "/servo/status", self._on_servo, 10)
        self.move_pub = self.create_publisher(RelativeMove, "/chassis/move", 10)
        self.velocity_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.cancel_pub = self.create_publisher(UInt32, "/chassis/cancel", 10)
        self.estop_pub = self.create_publisher(Bool, "/chassis/estop", 10)
        self.servo_pub = self.create_publisher(ServoCommand, "/servo/command", 10)

    def _on_chassis(self, message):
        self.chassis_status = message
        self.chassis_status_at = time.monotonic()

    def _on_servo(self, message):
        self.servo_status = message

    def wait_for(self, predicate, timeout_s):
        end = time.monotonic() + timeout_s
        while time.monotonic() < end:
            rclpy.spin_once(self, timeout_sec=max(0.0, min(0.1, end - time.monotonic())))
            if predicate():
                return True
        return False

    def wait_for_subscriber(self, publisher):
        if not self.wait_for(lambda: publisher.get_subscription_count() > 0, 5.0):
            raise RuntimeError("ESP32 订阅者未出现；检查 Agent、串口和固件")


def steering_feedback(status):
    left_front, left_rear, right_front, right_rear = status.wheel_target_mps
    right_minus_left_cm_s = 50.0 * ((right_front + right_rear) - (left_front + left_rear))
    return (f"实测角速度={math.degrees(status.wz_rad_s):+.1f}°/s，"
            f"目标轮速差(右−左)={right_minus_left_cm_s:+.1f} cm/s")


def move(client, args):
    message = RelativeMove()
    message.request_id = request_id()
    message.dx_m = args.dx_mm / 1000.0
    message.dy_m = args.dy_mm / 1000.0
    message.dyaw_rad = math.radians(args.yaw_deg)
    message.max_linear_speed_mps = args.linear_cm_s / 100.0
    message.max_angular_speed_rad_s = math.radians(args.angular_deg_s)
    ideal_s = max(math.hypot(message.dx_m, message.dy_m) / message.max_linear_speed_mps,
                  abs(message.dyaw_rad) / message.max_angular_speed_rad_s)
    message.timeout_ms = args.timeout_ms or math.ceil((ideal_s + 8.0) * 1000)
    client.wait_for_subscriber(client.move_pub)
    client.move_pub.publish(message)
    print(f"已发送动作 id={message.request_id}，目标=({args.dx_mm:g}, {args.dy_mm:g}) mm, "
          f"{args.yaw_deg:g}°，超时={message.timeout_ms} ms")

    if not client.wait_for(lambda: client.chassis_status is not None and
                           client.chassis_status.last_command_id == message.request_id, 5.0):
        raise RuntimeError("未收到命令接收回报")
    status = client.chassis_status
    if status.last_command_result != ChassisStatus.COMMAND_ACCEPTED:
        if status.last_command_error == 0x105 and args.yaw_deg == 0:
            raise RuntimeError("ESP32 拒绝平移（261）：IMU 航向暂不可用。请停车等待静止标定。")
        raise RuntimeError(f"命令被拒绝，ESP 错误码={status.last_command_error}")

    end = time.monotonic() + message.timeout_ms / 1000.0 + 5.0
    last_progress_print = 0.0
    while time.monotonic() < end:
        rclpy.spin_once(client, timeout_sec=0.2)
        if time.monotonic() - client.chassis_status_at > 2.0:
            raise RuntimeError("底盘状态超过 2 秒未更新；立即确认底盘停止，必要时物理断电")
        status = client.chassis_status
        if status is None or status.action_id != message.request_id:
            continue
        if status.action_state == ChassisStatus.ACTION_RUNNING:
            now = time.monotonic()
            if now - last_progress_print >= 1.0:
                wheels = ", ".join(
                    f"M{i + 1}={status.wheel_target_mps[i] * 100:+.0f}/"
                    f"{status.wheel_measured_mps[i] * 100:+.0f} cm/s "
                    f"{status.wheel_duty[i] * 100:+.0f}% count={status.wheel_encoder_count[i]}"
                    for i in range(4)
                )
                print(f"运行中 剩余=({status.remaining_x_m * 100:+.1f}, "
                      f"{status.remaining_y_m * 100:+.1f}) cm，"
                      f"航向误差(目标−估计)={math.degrees(status.remaining_yaw_rad):+.1f}°，"
                      f"{steering_feedback(status)}；{wheels}")
                last_progress_print = now
            continue
        print(f"动作结果 state={status.action_state}, fault={status.fault}, "
              f"剩余=({status.remaining_x_m:.3f}, {status.remaining_y_m:.3f}) m, "
              f"{math.degrees(status.remaining_yaw_rad):.1f}°")
        if (status.action_state == ChassisStatus.ACTION_FAULT and
                status.fault == ChassisStatus.FAULT_NONE and args.yaw_deg == 0):
            raise RuntimeError("本次平移已中止：IMU 航向失去连续性。请停车等待静止标定，再发新指令。")
        if status.action_state != ChassisStatus.ACTION_SUCCEEDED:
            raise RuntimeError("动作未成功完成；请查看 /chassis/status")
        return
    raise RuntimeError("等待动作结果超时；先确认底盘已安全停止")


def servo(client, args):
    client.wait_for_subscriber(client.servo_pub)
    message = ServoCommand(request_id=request_id(), servo_id=args.id,
                           angle_deg=args.angle,
                           speed_deg_s=args.speed_deg_s if args.speed_deg_s is not None else 0.0)
    client.servo_pub.publish(message)
    if not client.wait_for(lambda: client.servo_status is not None and
                           client.servo_status.request_id == message.request_id, 5.0):
        raise RuntimeError("未收到舵机回报")
    status = client.servo_status
    mode = (f"max_speed={args.speed_deg_s:g}°/s" if args.speed_deg_s is not None
            else "直接设置（无插值）")
    print(f"S{status.servo_id}: accepted={status.accepted}, "
          f"target={status.angle_deg}°, {mode}, "
          f"target_pulse={status.pulse_us} us, error={status.error_code}")
    if not status.accepted:
        raise RuntimeError("舵机命令被拒绝")


def set_imu_heading(node, enabled):
    from std_srvs.srv import SetBool

    service = node.create_client(SetBool, "/chassis/imu_heading")
    if not service.wait_for_service(timeout_sec=5.0):
        raise RuntimeError("未发现 /chassis/imu_heading 服务，请检查 Agent 和 ESP32 固件版本")
    future = service.call_async(SetBool.Request(data=enabled))
    rclpy.spin_until_future_complete(node, future, timeout_sec=5.0)
    if not future.done():
        raise RuntimeError("等待 ESP32 确认超时，IMU 航向校正的开关状态未知")
    response = future.result()
    if not response.success:
        raise RuntimeError(f"ESP32 拒绝切换 IMU 航向校正：{response.message}")
    print("ESP32 已确认 IMU 航向校正" + ("开启" if enabled else "关闭"))
    if response.message:
        print(response.message)


def watch_imu_heading(node):
    if not node.wait_for(lambda: node.chassis_status is not None, 5.0):
        raise RuntimeError("未收到 /chassis/status，请检查 Agent 和 ESP32 连接")
    last_print = None
    while rclpy.ok():
        if time.monotonic() - node.chassis_status_at > 2.0:
            raise RuntimeError("超过 2 秒未收到 /chassis/status，航向观测中断")
        if last_print is None or node.chassis_status_at - last_print >= 0.25:
            status = node.chassis_status
            print(f"里程计航向={math.degrees(status.yaw_rad):+.1f}°，"
                  f"{steering_feedback(status)}", flush=True)
            last_print = node.chassis_status_at
        rclpy.spin_once(node, timeout_sec=0.1)


def velocity(client, args):
    client.wait_for_subscriber(client.velocity_pub)
    message = Twist()
    message.linear.x = args.vx_cm_s / 100.0
    message.linear.y = args.vy_cm_s / 100.0
    message.angular.z = math.radians(args.wz_deg_s)
    end = time.monotonic() + args.seconds
    next_publish = time.monotonic()
    try:
        while time.monotonic() < end:
            now = time.monotonic()
            if now >= next_publish:
                client.velocity_pub.publish(message)
                next_publish += VELOCITY_PERIOD_S
                if next_publish <= now:
                    next_publish = now + VELOCITY_PERIOD_S
            rclpy.spin_once(client, timeout_sec=max(
                0.0, min(next_publish - time.monotonic(), end - time.monotonic())))
    finally:
        client.velocity_pub.publish(Twist())
    print("速度指令已停止刷新；ESP32 还设有 500 ms 超时保护")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("move", help="底盘相对动作；正 X 前进、正 Y 左移、正角逆时针")
    p.add_argument("--dx-mm", type=float, default=0.0)
    p.add_argument("--dy-mm", type=float, default=0.0)
    p.add_argument("--yaw-deg", type=float, default=0.0)
    p.add_argument("--linear-cm-s", type=float, default=8.0)
    p.add_argument("--angular-deg-s", type=float, default=30.0)
    p.add_argument("--timeout-ms", type=int, default=0)

    p = commands.add_parser("servo", help="舵机角度：S1/S2，0～180°")
    p.add_argument("--id", type=int, choices=(1, 2), required=True)
    p.add_argument("--angle", type=int, required=True)
    p.add_argument("--speed-deg-s", type=float,
                   help="指定最大转速 1～180°/s 时平滑插值；不指定则直接到目标角度")

    p = commands.add_parser("velocity", help="持续发送 /cmd_vel，结束时发送零速度")
    p.add_argument("--vx-cm-s", type=float, default=0.0)
    p.add_argument("--vy-cm-s", type=float, default=0.0)
    p.add_argument("--wz-deg-s", type=float, default=0.0)
    p.add_argument("--seconds", type=float, default=1.0)

    p = commands.add_parser("imu", help="切换平移航向校正，或监看底盘航向与轮速目标")
    p.add_argument("state", choices=("on", "off", "watch"))

    commands.add_parser("estop", help="锁存软件急停")
    commands.add_parser("clear", help="仅解除手动软件急停")
    p = commands.add_parser("cancel", help="取消指定动作")
    p.add_argument("--id", type=int, required=True)

    args = parser.parse_args()
    if args.command == "move" and (args.linear_cm_s <= 0 or args.angular_deg_s <= 0 or
                                   args.timeout_ms < 0 or not all(math.isfinite(x) for x in
                                   (args.dx_mm, args.dy_mm, args.yaw_deg, args.linear_cm_s,
                                    args.angular_deg_s))):
        parser.error("动作距离和速度必须为有限数，速度须大于零，超时不能为负")
    if args.command == "servo" and (not 0 <= args.angle <= 180 or
                                     (args.speed_deg_s is not None and
                                      (not math.isfinite(args.speed_deg_s) or
                                       not 1.0 <= args.speed_deg_s <= 180.0))):
        parser.error("舵机角度须为 0～180°，最大转速须为 1～180°/s 的有限数")
    if args.command == "velocity" and (args.seconds <= 0 or not all(math.isfinite(x) for x in
                                        (args.vx_cm_s, args.vy_cm_s, args.wz_deg_s))):
        parser.error("速度必须为有限数，持续时间须大于零")
    if args.command == "cancel" and not 0 < args.id <= 0xFFFFFFFF:
        parser.error("请求号必须在 1～4294967295")

    rclpy.init()
    watching = args.command == "imu" and args.state == "watch"
    client = ChassisClient(status_only=watching)
    try:
        if args.command == "move":
            move(client, args)
        elif args.command == "servo":
            servo(client, args)
        elif args.command == "velocity":
            velocity(client, args)
        elif watching:
            watch_imu_heading(client)
        elif args.command == "imu":
            set_imu_heading(client, args.state == "on")
        elif args.command == "estop":
            client.wait_for_subscriber(client.estop_pub)
            client.estop_pub.publish(Bool(data=True))
            if not client.wait_for(lambda: client.chassis_status is not None and
                                   client.chassis_status.emergency_stopped, 5.0):
                raise RuntimeError("未确认急停；立即使用物理断电")
            print("软件急停已锁存")
        elif args.command == "clear":
            client.wait_for_subscriber(client.estop_pub)
            client.estop_pub.publish(Bool(data=False))
            if not client.wait_for(lambda: client.chassis_status is not None and
                                   not client.chassis_status.emergency_stopped, 5.0):
                raise RuntimeError("急停未解除；检查 fault，故障需排查后重启")
            print("手动急停已解除")
        else:
            client.wait_for_subscriber(client.cancel_pub)
            client.cancel_pub.publish(UInt32(data=args.id))
            print(f"已发送取消动作 id={args.id}；请核对 /chassis/status")
    except (KeyboardInterrupt, ExternalShutdownException):
        if not watching:
            raise
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from None
    finally:
        client.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()

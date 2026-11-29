#!/usr/bin/env python3
"""记录手推小车时的 IMU 连续航向，用地面上同向的参考线做回线标记。

树莓派两个终端均先加载 ROS 与工作区环境。若底盘 Agent 已启动，直接运行测试。
终端一：ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
终端二：python3 ~/microros_ws/tests/imu_drift_test.py
"""
import argparse
import csv
import math
import os
from pathlib import Path
import select
import signal
import sys
import tempfile
import time


SAMPLE_PERIOD = 1.0
LINK_TIMEOUT = 2.5


def read_heading(reply):
    if not reply.success:
        raise ValueError(reply.message)
    fields = dict(token.split("=", 1) for token in reply.message.split() if "=" in token)
    angle = float(fields["gyro_yaw_deg"])
    epoch = int(fields["epoch"])
    if not math.isfinite(angle) or not 0 <= epoch <= 0xFFFFFFFF:
        raise ValueError("无有效 IMU 读数")
    return angle, epoch


class Recording:
    def __init__(self, samples_file, marks_file):
        self.samples = csv.writer(samples_file)
        self.marks = csv.writer(marks_file)
        self.samples.writerow(("t_s", "segment", "epoch", "gyro_deg", "encoder_deg",
                               "status_age_s", "event"))
        self.marks.writerow(("t_s", "segment", "mark", "epoch", "gyro_deg",
                             "relative_deg", "error_deg"))
        self.start = time.monotonic()
        self.segment = 0
        self.epoch = None
        self.reference = None
        self.mark_time = None
        self.last_sample = None
        self.warning = None
        self.last_display = self.start

    def gap(self, now, reason):
        if self.warning == reason:
            return
        self.samples.writerow((f"{now-self.start:.3f}", self.segment, "", "", "", "", reason))
        if self.epoch is not None:
            print(f"参考已失效（{reason}）。恢复后请重新对齐参考线。", flush=True)
        else:
            print(reason, flush=True)
        self.epoch = self.reference = self.mark_time = self.last_sample = None
        self.warning = reason

    def request_mark(self, now):
        if self.epoch is None:
            print("请等有效读数，再对齐参考线按回车。", flush=True)
            return
        self.mark_time = now
        print("请保持同一朝向，正在读取标记。", flush=True)

    def sample(self, now, requested, gyro, epoch, encoder, status_age):
        if self.epoch is not None and (epoch != self.epoch or now-self.last_sample > LINK_TIMEOUT):
            self.gap(now, "IMU epoch 改变" if epoch != self.epoch else "采样中断")
        if self.epoch is None:
            self.epoch = epoch
            self.segment += 1
            print("开始记录，请对齐参考线后按回车。", flush=True)
        self.warning = None
        self.last_sample = now
        elapsed = now-self.start
        self.samples.writerow((f"{elapsed:.3f}", self.segment, epoch, f"{gyro:.1f}",
                               f"{encoder:.3f}", f"{status_age:.3f}", "sample"))
        if self.mark_time is not None and requested >= self.mark_time:
            self.mark_time = None
            first = self.reference is None
            if first:
                self.reference = gyro
            relative = gyro - self.reference
            error = math.remainder(relative, 360.0)
            self.marks.writerow((f"{elapsed:.3f}", self.segment, "reference" if first else "return",
                                 epoch, f"{gyro:.1f}", f"{relative:.1f}", f"{error:.1f}"))
            message = ("基准已记录，现在可以手动移动小车。" if first else
                       f"回线误差 {error:+.1f}°，相对基准的累计转角 {relative:+.1f}°。")
            print(message, flush=True)
        if now-self.last_display >= 10:
            self.last_display = now
            print(f"{elapsed/60:.1f} 分钟　IMU 连续航向 {gyro:+.1f}°", flush=True)


def monitor(node, recording, running):
    import rclpy
    from chassis_interfaces.msg import ChassisStatus
    from rclpy.qos import QoSProfile, ReliabilityPolicy
    from std_srvs.srv import SetBool

    latest = None
    status_time = 0.

    def on_status(message):
        nonlocal latest, status_time
        latest, status_time = message, time.monotonic()

    status_qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
    node.create_subscription(ChassisStatus, "/chassis/status", on_status, status_qos)
    client = node.create_client(SetBool, "/chassis/imu_heading")
    pending = None
    requested = next_query = 0.
    buffered = b""
    while running() and rclpy.ok():
        rclpy.spin_once(node, timeout_sec=0.05)
        now = time.monotonic()
        if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
            chunk = os.read(sys.stdin.fileno(), 4096)
            if not chunk:
                break
            buffered += chunk
            while b"\n" in buffered:
                line, buffered = buffered.split(b"\n", 1)
                if line.strip().lower() == b"q":
                    return
                if not line.strip():
                    recording.request_mark(now)
                else:
                    print("回车标记已对回参考线，q 回车结束。", flush=True)

        if latest is None or now-status_time > LINK_TIMEOUT:
            reason = "等候 /chassis/status"
        elif latest.action_state == latest.ACTION_RUNNING or any(abs(v) > .0001 for v in latest.wheel_target_mps):
            reason = "底盘仍有运动指令，请退出遥控或搬运任务"
        elif not client.service_is_ready():
            reason = "等候 /chassis/imu_heading"
        else:
            reason = None
        if reason:
            if pending is not None:
                client.remove_pending_request(pending)
                pending = None
            recording.gap(now, reason)
            continue
        if pending is not None:
            if now-requested > LINK_TIMEOUT:
                client.remove_pending_request(pending)
                pending = None
                recording.gap(now, "IMU 服务响应超时")
            elif pending.done():
                try:
                    gyro, epoch = read_heading(pending.result())
                except (AttributeError, KeyError, TypeError, ValueError, RuntimeError) as exc:
                    recording.gap(now, f"IMU 读数不可用（{exc}）")
                else:
                    recording.sample(now, requested, gyro, epoch, math.degrees(latest.yaw_rad), now-status_time)
                pending = None
        if pending is None and now >= next_query:
            # The deployed service includes raw gyro yaw in its response. True
            # enables heading assistance once and is idempotent on later calls.
            # It does not command a motor or reset the integrated gyro angle.
            pending = client.call_async(SetBool.Request(data=True))
            requested, next_query = now, now + SAMPLE_PERIOD


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent/"imu_drift_runs",
                        help="每次测试在此目录下创建独立子目录")
    args = parser.parse_args()
    try:
        import rclpy
        from rclpy.signals import SignalHandlerOptions
        from chassis_interfaces.msg import ChassisStatus  # noqa: F401
    except ImportError as exc:
        parser.exit(2, f"请先加载 ROS 2 和 microros_ws 的环境（{exc}）。\n")
    running = True

    def stop(signum, frame):
        nonlocal running
        running = False

    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, stop)
    args.output.mkdir(parents=True, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%d_%H%M%S_"), dir=args.output))
    print(f"本次长测目录：{run_dir.resolve()}", flush=True)
    print("将车头对齐地面参考线。看到开始记录后按回车设基准；每次对回同一方向再按回车。"
          "q 回车或 Ctrl+C 结束。", flush=True)
    rclpy.init(args=[], signal_handler_options=SignalHandlerOptions.NO)
    node = rclpy.create_node("imu_drift_test")
    try:
        with (open(run_dir/"samples.csv", "x", newline="", buffering=1) as samples,
              open(run_dir/"marks.csv", "x", newline="", buffering=1) as marks):
            monitor(node, Recording(samples, marks), lambda: running)
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
    print(f"已保存：{run_dir.resolve()}", flush=True)


if __name__ == "__main__":
    main()

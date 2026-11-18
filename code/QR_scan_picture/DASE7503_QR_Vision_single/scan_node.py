#!/usr/bin/env python3
"""每次 ROS 触发只确认一个作业码，先保存比赛证据，再返回原文。"""
from datetime import datetime
import json
import math
from pathlib import Path
import tempfile
import time
from uuid import uuid4

import cv2
from cv_bridge import CvBridge, CvBridgeError
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Image
from std_msgs.msg import Empty, String

from qr_reader import QrReader


def save_result(directory, frame, label):
    stem = f'{datetime.now():%Y%m%d_%H%M%S_%f}_{label.text}_{uuid4().hex[:8]}'
    image_path = directory / f'{stem}.png'
    text_path = directory / f'{stem}.txt'
    marked = cv2.copyMakeBorder(frame, 48, 0, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    polygon = np.array(label.corners, dtype=np.int32)
    polygon[:, 1] += 48
    cv2.polylines(marked, [polygon], True, (25, 180, 25), 2)
    cv2.putText(marked, label.text, (12, 33), cv2.FONT_HERSHEY_SIMPLEX,
                0.95, (20, 20, 20), 2, cv2.LINE_AA)
    with tempfile.TemporaryDirectory(dir=directory) as staging:
        tmp = Path(staging)
        if not cv2.imwrite(str(tmp / 'capture.png'), marked):
            raise OSError('PNG 写入失败')
        (tmp / 'code.txt').write_text(label.text, encoding='utf-8')
        (tmp / 'capture.png').replace(image_path)
        try:
            (tmp / 'code.txt').replace(text_path)
        except OSError:
            image_path.unlink(missing_ok=True)
            raise
    return image_path, text_path


class QrScanNode(Node):
    def __init__(self):
        super().__init__('qr_scan')
        default_dir = str(Path(__file__).resolve().parent / 'results')
        self.output_dir = Path(self.declare_parameter('output_dir', default_dir).value).expanduser().resolve()
        self.timeout = self.declare_parameter('timeout_s', 10.0).value
        if not math.isfinite(self.timeout) or self.timeout <= 0:
            raise ValueError('timeout_s 必须是大于零的秒数')
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.reader = QrReader()
        self.bridge = CvBridge()
        self.image_sub = None
        self.last_frame = None
        self.text_pub = self.create_publisher(String, '/vision/qr_text', 10)
        self.status_pub = self.create_publisher(String, '/vision/status', 10)
        self.create_subscription(Empty, '/vision/scan', self.start_scan, 10)
        self.create_timer(0.2, self.check_timeout)
        self.get_logger().info(f'等待 /vision/scan，结果目录 {self.output_dir}')

    def status(self, state, **details):
        event = {'state': state, 'frames': self.frames, **details}
        self.status_pub.publish(String(data=json.dumps(event, ensure_ascii=False)))

    def start_scan(self, _message):
        if self.image_sub is not None:
            self.get_logger().info('本次扫码仍在进行')
            return
        self.frames = 0
        self.last_reason = '没有收到 /camera/image_raw 图像'
        self.deadline = time.monotonic() + self.timeout
        topic = '/camera/image_raw'
        sources = self.get_publishers_info_by_topic(self.resolve_topic_name(topic))
        reliability = ReliabilityPolicy.BEST_EFFORT
        if sources and all(s.qos_profile.reliability == ReliabilityPolicy.RELIABLE for s in sources):
            reliability = ReliabilityPolicy.RELIABLE
        qos = QoSProfile(depth=1, reliability=reliability)
        self.image_sub = self.create_subscription(Image, topic, self.on_image, qos)
        self.status('SCANNING')
        self.get_logger().info(f'开始扫码，最多等待 {self.timeout:g} 秒')

    def stop_scan(self):
        self.destroy_subscription(self.image_sub)
        self.image_sub = None
        self.last_frame = None

    def check_timeout(self):
        if self.image_sub is None or time.monotonic() < self.deadline:
            return
        details = {'reason': self.last_reason}
        if self.last_frame is not None:
            path = self.output_dir / 'diagnostics' / 'last_timeout.png'
            try:
                path.parent.mkdir(exist_ok=True)
                if not cv2.imwrite(str(path), self.last_frame):
                    raise OSError('PNG 写入失败')
                details['image'] = str(path)
            except (OSError, cv2.error) as exc:
                self.get_logger().error(f'诊断图保存失败 {exc}')
        self.status('TIMEOUT', **details)
        self.get_logger().warning(f'扫码超时，收到 {self.frames} 帧。{self.last_reason} {details.get("image", "")}')
        self.stop_scan()

    def on_image(self, msg):
        if self.image_sub is None or time.monotonic() >= self.deadline:
            self.check_timeout()
            return
        self.frames += 1
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            self.last_frame = frame
            label, self.last_reason = self.reader.read(frame)
            if time.monotonic() >= self.deadline:
                self.check_timeout()
                return
            if label is None:
                return
            image_path, text_path = save_result(self.output_dir, frame, label)
        except (CvBridgeError, cv2.error, OSError, ValueError, RuntimeError) as exc:
            self.get_logger().error(f'扫码失败 {exc}')
            self.status('ERROR', reason=str(exc))
            self.stop_scan()
            return
        self.text_pub.publish(String(data=label.text))
        self.status('SUCCEEDED', text=label.text, center_px=label.center, corners_px=label.corners,
                    width=msg.width, height=msg.height, frame_id=msg.header.frame_id,
                    stamp_sec=msg.header.stamp.sec, stamp_nanosec=msg.header.stamp.nanosec,
                    screenshot=str(image_path), text_file=str(text_path))
        self.get_logger().info(f'识别成功 {label.text}，截图 {image_path}')
        self.stop_scan()


def main():
    rclpy.init()
    node = QrScanNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

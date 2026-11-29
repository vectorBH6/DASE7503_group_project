#!/usr/bin/env python3
"""按卷尺位置拍四张原尺寸照片，供离线量取二维码四角。"""

import argparse
import json
from pathlib import Path
import tempfile
import time
import zipfile

from qr_distance import DISTANCES_CM


class FrameReader:
    def __init__(self, node, topic):
        import rclpy
        from cv_bridge import CvBridge, CvBridgeError
        from rclpy.qos import QoSProfile, ReliabilityPolicy
        from sensor_msgs.msg import Image

        self.node = node
        self.topic = topic
        self.message = None
        self.bridge = CvBridge()
        self.bridge_error = CvBridgeError
        self.spin_once = rclpy.spin_once
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        node.create_subscription(Image, topic, self._receive, qos)

    def _receive(self, message):
        self.message = message

    def read_frame(self, timeout_s=5.0):
        trigger = self.node.get_clock().now().nanoseconds
        deadline = time.monotonic() + timeout_s
        self.message = None
        reason = "未收到新图"
        while (remaining := deadline - time.monotonic()) > 0:
            self.spin_once(self.node, timeout_sec=min(remaining, 0.1))
            msg, self.message = self.message, None
            if msg is None:
                continue
            stamp = msg.header.stamp
            if stamp.sec * 1_000_000_000 + stamp.nanosec <= trigger:
                reason = "相机图像时间戳早于按键"
                continue
            # Keep native monochrome and supported colour bit depths in the PNG.
            encoding = (msg.encoding if msg.encoding in ("mono8", "mono16", "bgr8", "bgr16")
                        else "bgr16" if msg.encoding == "rgb16" else "bgr8")
            try:
                frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding=encoding)
            except self.bridge_error as exc:
                reason = str(exc)
                continue
            return frame, dict(stamp=[stamp.sec, stamp.nanosec], frame_id=msg.header.frame_id)
        raise TimeoutError(f"{self.topic} 在 {timeout_s:g} 秒内没有可保存的新图（{reason}）")


def capture_photos(directory, read_frame, *, prompt=input):
    import cv2

    photos = []
    manifest = directory / "manifest.json"
    print("用同一张二维码正对镜头，卷尺从同一车头标记量到码面。", flush=True)
    for cm in DISTANCES_CM:
        while True:
            try:
                answer = prompt(f"车头距码面 {cm} cm，摆好后回车拍照（q 退出） ")
            except EOFError:
                return None
            if answer.strip().lower() == "q":
                return None
            try:
                frame, metadata = read_frame()
                break
            except TimeoutError as exc:
                print(f"本张未拍。{exc}。检查相机后在此距离重试。", flush=True)
        name = f"{cm}cm.png"
        # Publish only completely written images and manifests, including on interruption.
        with tempfile.TemporaryDirectory(dir=directory) as staging:
            stage = Path(staging)
            if not cv2.imwrite(str(stage/name), frame):
                raise OSError(f"写入 {name} 失败")
            height, width = frame.shape[:2]
            photos.append(dict(image=name, distance_cm=cm, width=width, height=height,
                               frame_id=metadata["frame_id"], stamp=metadata["stamp"]))
            (stage/manifest.name).write_text(json.dumps({"photos": photos}, ensure_ascii=False,
                                                        indent=2) + "\n", encoding="utf-8")
            (stage/name).replace(directory/name)
            (stage/manifest.name).replace(manifest)
        print(f"已保存 {name}（{width} × {height}）", flush=True)
    archive = directory / "photos.zip"
    with tempfile.TemporaryDirectory(dir=directory) as staging:
        staged_zip = Path(staging)/archive.name
        with zipfile.ZipFile(staged_zip, "w") as package:
            package.write(manifest, manifest.name)
            for photo in photos:
                package.write(directory/photo["image"], photo["image"])
        staged_zip.replace(archive)
    print(f"四张原图已保存，请发送 {archive}", flush=True)
    return archive


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="包含相机话题 vision.image_topic 的 field.json")
    parser.add_argument("--output", type=Path, default=Path("qr_distance_runs"))
    args = parser.parse_args(argv)
    cfg = json.loads(args.config.read_text(encoding="utf-8")) if args.config else {}
    topic = cfg.get("vision", {}).get("image_topic", "/camera/image_raw")

    import rclpy
    rclpy.init(args=[])
    node = None
    try:
        node = rclpy.create_node("rack_ruler_photos")
        reader = FrameReader(node, topic)
        args.output.mkdir(parents=True, exist_ok=True)
        directory = Path(tempfile.mkdtemp(prefix="photos_", dir=args.output)).resolve()
        print(f"本次拍照目录：{directory}", flush=True)
        capture_photos(directory, reader.read_frame)
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130) from None
    except (ImportError, OSError, ValueError, RuntimeError) as exc:
        raise SystemExit(str(exc)) from None

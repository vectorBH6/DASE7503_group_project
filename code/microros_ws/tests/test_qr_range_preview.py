import base64
from contextlib import redirect_stdout
import io
import json
import os
import sys
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
from urllib.error import URLError
from urllib.request import urlopen

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = np = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exmaple"))
from qr_range_preview import RangePreview
import qr_distance
from rack_qr_scan import Vision


def corner_markers():
    image = np.zeros((96, 216, 3), dtype=np.uint8)
    image[:16, :16] = (0, 0, 230)
    image[:16, -16:] = (0, 230, 0)
    image[-16:, :16] = (230, 0, 0)
    image[-16:, -16:] = (220, 220, 220)
    return image


@unittest.skipIf(cv2 is None, "Camera preview requires OpenCV and NumPy")
class RangePreviewTest(unittest.TestCase):
    def test_whole_camera_image_visible_without_any_decode(self):
        preview = RangePreview()
        self.assertEqual(preview.snapshot()["status"], "waiting")
        frame = corner_markers()
        preview.stage(distance_cm=20, message="等待回车")
        preview.frame(frame, [20, 0])
        state = preview.snapshot()
        self.assertEqual(state["status"], "live")
        self.assertEqual(state["distance_cm"], 20)
        self.assertEqual((state["width"], state["height"]), (216, 96))
        self.assertIsNone(state["corners"])
        data = np.frombuffer(base64.b64decode(state["jpeg"]), dtype=np.uint8)
        decoded = cv2.imdecode(data, cv2.IMREAD_COLOR)
        self.assertEqual(decoded.shape, frame.shape)
        for y in (7, 88):
            for x in (7, 208):
                np.testing.assert_allclose(decoded[y, x], frame[y, x], atol=8)

    def test_corners_are_only_paired_with_the_exact_exposure(self):
        preview = RangePreview()
        frame = corner_markers()
        points = [[48, 12], [72, 12], [72, 36], [48, 36]]
        preview.frame(frame, [22, 1])
        preview.detection([22, 1], points, "RACKA_JH32")
        state = preview.snapshot()
        self.assertEqual(state["corners"], points)
        self.assertEqual(state["text"], "RACKA_JH32")
        preview.frame(frame, [22, 2])
        preview.detection([22, 1], points, "RACKA_JH32")
        state = preview.snapshot()
        self.assertIsNone(state["corners"])
        self.assertIsNone(state["text"])
        self.assertIsNone(preview.snapshot(since=state["seq"])["jpeg"])

    def test_ruler_can_mark_a_frame_that_was_already_displayed(self):
        preview = RangePreview()
        frame = corner_markers()
        stamp = SimpleNamespace(sec=21, nanosec=14)
        message = SimpleNamespace(header=SimpleNamespace(stamp=stamp))
        points = [[50, 20], [82, 20], [82, 52], [50, 52]]
        sample = dict(text="RACKA_JH32", stamp=[21, 14], frame_id="cam", width=216,
                      height=96, _image=frame, corners=points)
        with patch.dict(sys.modules, {"rclpy": Mock()}), patch.object(Vision, "__init__", return_value=None):
            with qr_distance.range_camera({}, Path("."), preview=preview) as camera:
                camera.node = Mock()
                camera.node.get_clock().now().nanoseconds = 21*10**9 + 15
                camera.config = dict(max_age_s=0.75)
                camera.bridge = SimpleNamespace(imgmsg_to_cv2=lambda *a, **kw: frame)
                camera.bridge_error = ValueError
                camera.cv = cv2
                camera._image(message)
                self.assertIsNone(preview.snapshot()["corners"])
                with patch.object(Vision, "_observe", return_value=sample):
                    camera.read_label("RACK", timeout=1)
                state = preview.snapshot()
                self.assertEqual(state["text"], "RACKA_JH32")
                self.assertEqual(state["corners"], points)

    def test_an_old_repeated_frame_does_not_report_live(self):
        preview = RangePreview()
        image = corner_markers()
        with patch("qr_range_preview.time.monotonic", return_value=1.0):
            preview.frame(image, [21, 1])
            seq = preview.snapshot()["seq"]
        with patch("qr_range_preview.time.monotonic", return_value=5.0):
            preview.frame(image, [21, 1])
            state = preview.snapshot(since=seq)
            self.assertEqual(state["status"], "stale")
            self.assertIsNone(state["jpeg"])
            preview.frame(image, [21, 2])
            self.assertEqual(preview.snapshot()["status"], "live")

    def test_terminal_wait_keeps_dispatching_camera_callbacks(self):
        preview = RangePreview()
        ready = threading.Event()
        seen = []
        image = corner_markers()

        def receive(_timeout):
            stamp = [24, len(seen) + 1]
            preview.frame(image, stamp)
            seen.append(preview.snapshot()["seq"])
            if len(seen) >= 2:
                ready.set()

        read_fd, write_fd = os.pipe()
        with os.fdopen(read_fd, "r") as read_end, os.fdopen(write_fd, "w") as write_end:
            def press_enter():
                ready.wait(timeout=0.7)
                write_end.write("\n")
                write_end.flush()
            sender = threading.Thread(target=press_enter)
            sender.start()
            try:
                vision = SimpleNamespace(robot=SimpleNamespace(wait=receive))
                with patch("sys.stdin", read_end), redirect_stdout(io.StringIO()):
                    self.assertEqual(qr_distance.ruler_input(vision, "20 cm"), "")
            finally:
                sender.join(2)
        self.assertGreaterEqual(len(set(seen)), 2)

    def test_web_server_replies_and_releases_its_port(self):
        try:
            manager = RangePreview(host="127.0.0.1", port=0)
            preview = manager.__enter__()
        except PermissionError as exc:
            self.skipTest(f"Loopback sockets unavailable: {exc}")
        try:
            url = f"http://127.0.0.1:{preview.port}"
            with urlopen(url + "/", timeout=2) as response:
                self.assertEqual(response.headers.get_content_type(), "text/html")
                self.assertIn("state.json", response.read().decode("utf-8"))
            preview.frame(corner_markers(), [23, 1])
            with urlopen(url + "/state.json", timeout=2) as response:
                self.assertEqual(response.headers.get_content_type(), "application/json")
                state = json.load(response)
            self.assertIsNotNone(state["jpeg"])
            self.assertIsNone(state["corners"])
        finally:
            manager.__exit__(None, None, None)
        with self.assertRaises(URLError):
            urlopen(url + "/state.json", timeout=1)


if __name__ == "__main__":
    unittest.main()

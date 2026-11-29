import contextlib
import io
import json
import math
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = np = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exmaple"))
import qr_distance
from rack_mission import ready_pixel_dock
from rack_qr_scan import DEFAULT_VISION, Vision, VisionTimeout


TARGET = "RACKA_JH32"


def corners_for(width, height, center_x=144):
    return [(center_x + x*width/2, 120 + y*height/2)
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


class PixelDockPreflightTest(unittest.TestCase):
    def test_selected_racks_share_one_camera_check_and_each_tag_size_is_checked(self):
        model = dict(width=640, height=480, frame_id="optical", qr_side_m=0.04)
        config = {"vision": dict(DEFAULT_VISION, qr_side_overrides_m={})}
        vision = SimpleNamespace(image=None, node=Mock(), robot=Mock())
        stamp = SimpleNamespace(sec=1, nanosec=0)
        frame = SimpleNamespace(width=640, height=480, header=SimpleNamespace(stamp=stamp, frame_id="optical"))
        vision.robot.wait.side_effect = lambda seconds: setattr(vision, "image", frame)
        now = vision.node.get_clock.return_value.now
        now.return_value.nanoseconds = 10**9
        with patch.object(qr_distance, "load_model", return_value=model) as load:
            ready_pixel_dock(vision, config, "ADBC")
            vision.robot.wait.assert_called_once()
            now.assert_called_once()
            self.assertIs(vision.range_model, model)

            config["vision"]["qr_side_overrides_m"]["RACKC"] = 0.05
            with self.assertRaisesRegex(ValueError, "C 架的码边长"):
                ready_pixel_dock(vision, config, "ADBC")
            now.assert_called_once()
            # A separate single-rack run can use the same model.
            ready_pixel_dock(vision, config, "A")
            load.assert_called_once()


class RecordedVision(Vision):
    """Feed decoded frame sequences into the actual sampling loop without ROS hardware."""

    def __init__(self, directory):
        self.run_dir = directory
        self.cv, self.np = cv2, np
        self.config = dict(DEFAULT_VISION, mount=dict.fromkeys(DEFAULT_VISION["mount"], 0.),
                           intrinsics=dict(width=320, height=240, fx=260., fy=260., cx=160., cy=120.,
                                           distortion=[], distortion_model="plumb_bob"))
        self.ns = 0
        clock = SimpleNamespace(now=lambda: SimpleNamespace(nanoseconds=self.ns))
        self.node = SimpleNamespace(get_clock=lambda: clock)
        self.robot = SimpleNamespace(poll=self.next_frame, wait=self.next_frame)
        image = np.zeros((240, 320, 3), dtype=np.uint8)
        self.bridge = SimpleNamespace(imgmsg_to_cv2=lambda msg, desired_encoding: image)
        self.bridge_error = ValueError
        self.log = lambda *args, **kwargs: None
        self.image = None
        self.frames = iter(())

    def next_frame(self, seconds):
        self.ns += round(seconds * 1e9)
        sec, nanosec = divmod(self.ns, 10**9)
        self.labels = next(self.frames, [])
        stamp = SimpleNamespace(sec=sec, nanosec=nanosec)
        self.image = SimpleNamespace(width=320, height=240,
                                     header=SimpleNamespace(stamp=stamp, frame_id="optical"))

    def _frame_labels(self, gray, expected):
        return self.labels


@unittest.skipIf(cv2 is None, "Camera sampling requires OpenCV and NumPy")
class RangeSamplingTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.session = Path(directory.name) / "session"
        self.session.mkdir()
        self.vision = RecordedVision(self.session)
        clock = patch("time.monotonic", side_effect=lambda: self.vision.ns * 1e-9)
        clock.start()
        self.addCleanup(clock.stop)

    def test_calibrate_with_missed_decodes_between_valid_frames(self):
        distances = iter((23, 26, 30, 33))
        width_constant, height_constant = 1152., 1104.**2 / 1152.

        def position_target(prompt):
            cm = next(distances)
            self.assertIn(f"{cm} cm", prompt)
            labels = [(TARGET, corners_for(width_constant/cm, height_constant/cm))]
            self.vision.frames = iter([labels]*9 if cm == 23 else (labels, [], labels, [], labels))
            return ""

        with patch("builtins.input", side_effect=position_target), contextlib.redirect_stdout(io.StringIO()):
            model = qr_distance.calibrate(self.vision, self.session, "RACK", False, 0.5)
        self.assertEqual(model["text"], TARGET)
        self.assertEqual([p["distance_cm"] for p in model["points"]], [23, 26, 30, 33])
        saved = qr_distance.load_model(self.session.parent / "model.json")
        for point in saved["points"]:
            cm = point["distance_cm"]
            self.assertAlmostEqual(point["width_px"], width_constant/cm)
            self.assertAlmostEqual(point["height_px"], height_constant/cm)
            self.assertAlmostEqual(point["size_px"], 1104./cm)
            for key, expected in (("pixel_widths", width_constant/cm), ("pixel_heights", height_constant/cm)):
                self.assertEqual(len(point[key]), 3)
                for size in point[key]:
                    self.assertAlmostEqual(size, expected)
        for axis in ("width_anchors", "height_anchors"):
            self.assertEqual([cm for cm, _ in saved[axis]], [23, 26, 30, 33])
        self.assertEqual([check["distance_cm"] for check in saved["checks"]], [26, 30])
        # Disagree slightly on the two axes so relying on just one fails this check.
        sample = self.sample(corners_for(width_constant/26.2, height_constant/26.0))
        self.assertAlmostEqual(qr_distance.estimate_sample_cm(saved, sample, self.vision.config), 26.1)
        margin = qr_distance.rack_far_margin_cm(saved)
        for cm in (33.08, 35, 50, 60, 65):
            sample = self.sample(corners_for(width_constant/cm, height_constant/cm))
            with self.subTest(cm=cm):
                gap, extrapolated = qr_distance.estimate_sample(saved, sample, self.vision.config, far_margin_cm=margin)
                self.assertAlmostEqual(gap, cm)
                self.assertTrue(extrapolated)
                with self.assertRaisesRegex(ValueError, "超出标定范围"):
                    qr_distance.estimate_sample_cm(saved, sample, self.vision.config)
        for cm in (22.99, 65.01):
            with self.subTest(cm=cm), self.assertRaisesRegex(ValueError, "超出标定范围"):
                qr_distance.estimate_sample_cm(saved, self.sample(corners_for(width_constant/cm, height_constant/cm)),
                                               self.vision.config, far_margin_cm=margin)

    @staticmethod
    def sample(corners):
        return dict(text=TARGET, width=320, height=240, frame_id="optical", corners=corners)

    def test_legacy_area_only_model(self):
        model = dict(text=TARGET, width=320, height=240, frame_id="optical",
                     plain_text=False, tolerance_cm=0.5, qr_side_m=0.04,
                     points=[dict(distance_cm=cm, size_px=1104/cm, pixel_sizes=[1104/cm]*3)
                             for cm in (20, 24, 28, 32)])
        path = self.session / "model.json"
        path.write_text(json.dumps(model))
        saved = qr_distance.load_model(path)
        self.assertEqual([cm for cm, _ in saved["anchors"]], [20, 32])
        self.assertEqual([check["distance_cm"] for check in saved["checks"]], [24, 28])
        sample = self.sample(corners_for(1104/26, 1104/26))
        self.assertAlmostEqual(qr_distance.estimate_sample_cm(saved, sample, self.vision.config), 26)

    def test_limited_three_photo_model_rechecks_middle_and_rejects_extrapolation(self):
        model = dict(text=TARGET, width=320, height=240, frame_id="optical", plain_text=False,
                     source="three_photos", tolerance_cm=0.5, qr_side_m=.04, points=[])
        for cm in (23, 26, 30):
            w, h = 1176/cm, 1200/cm
            size = math.sqrt(w*h)
            model["points"].append(dict(distance_cm=cm, width_px=w, height_px=h, size_px=size,
                                        pixel_widths=[w], pixel_heights=[h], pixel_sizes=[size]))
        path = self.session / "three.json"
        path.write_text(json.dumps(model))
        saved = qr_distance.load_model(path)
        self.assertEqual([c["distance_cm"] for c in saved["checks"]], [26])
        self.assertEqual(qr_distance.rack_far_margin_cm(saved), 2.0)
        for cm in (22, 31):
            with self.assertRaisesRegex(ValueError, "超出标定范围"):
                qr_distance.estimate_sample_cm(saved, self.sample(corners_for(1176/cm, 1200/cm)),
                                               self.vision.config)
        model["points"][1]["distance_cm"] = 27
        path.write_text(json.dumps(model))
        with self.assertRaises(ValueError):
            qr_distance.load_model(path)

    def test_reported_width_height_and_model_size(self):
        corners = [(120, 98), (168, 98), (168, 142), (120, 142)]
        hit = [(TARGET, corners)]
        self.vision.frames = iter((hit, [], hit, [], hit))
        sample = qr_distance.capture_stationary(self.vision, TARGET, timeout_s=0.30)
        self.assertAlmostEqual(sample["width_px"], 48)
        self.assertAlmostEqual(sample["height_px"], 44)
        self.assertAlmostEqual(sample["size_px"], math.sqrt(48*44))
        self.assertEqual(len({tuple(s["stamp"]) for s in sample["observations"]}), 3)

    def test_ruler_rejects_inconsistent_hits(self):
        for squares in ([corners_for(46, 46, x) for x in (100, 140, 180)],
                        [corners_for(side, side) for side in (42, 55, 67)]):
            with self.subTest(squares=squares):
                self.vision.frames = iter([[(TARGET, corners)] for corners in squares])
                with self.assertRaises((ValueError, VisionTimeout)):
                    qr_distance.capture_stationary(self.vision, TARGET, timeout_s=0.30)

    def test_mission_still_requires_consecutive_frames(self):
        hit = [(TARGET, corners_for(46, 46))]
        self.vision.frames = iter([hit, [], hit, [], hit])
        with self.assertRaises(VisionTimeout):
            self.vision.observe(TARGET, timeout=0.30, metric=True)
        self.vision.frames = iter([hit, hit, hit])
        sample = self.vision.observe(TARGET, timeout=0.30, metric=True)
        self.assertEqual(sample["stable_count"], 3)
        self.assertEqual(len({tuple(s["stamp"]) for s in sample["observations"]}), 3)

    def test_station_text_only_accepts_first_fresh_unique_match(self):
        corners = corners_for(46, 46)
        for expected in ("START", "END"):
            with self.subTest(expected=expected):
                other = "END" if expected == "START" else "START"
                self.vision.frames = iter([[(other, corners)], [(expected, corners)] * 2, [(expected, corners)]])
                sample = self.vision.observe(expected, timeout=0.30, metric=False)
                self.assertEqual((sample["text"], sample["stable_count"]), (expected, 1))

    def test_paper_range_preserves_payload_and_safe_diagnostics(self):
        text = "https://test.invalid/tag/1"
        with patch.dict(sys.modules, {"rclpy": Mock()}), patch.object(Vision, "__init__", return_value=None):
            with qr_distance.range_camera({}, self.session, plain_text=True) as camera:
                def validate_target(expected, timeout, metric, count):
                    self.assertNotIn("/", str(expected))
                    self.assertTrue(camera._matches(expected, text))
                    self.assertTrue(camera._matches(expected, TARGET))
                    self.assertFalse(camera._matches(expected, "unrelated"))
                    self.assertFalse(metric)
                    self.assertEqual(count, 1)
                    return dict(text=text, corners=corners_for(46, 46), width=320,
                                height=240, frame_id="optical")
                with patch.object(camera, "_observe", side_effect=validate_target):
                    camera.read_label(("RACK", text), timeout=1.)


if __name__ == "__main__":
    unittest.main()

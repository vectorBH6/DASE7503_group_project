import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from zipfile import ZipFile

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = np = None

EXAMPLES = Path(__file__).resolve().parents[1] / "exmaple"
sys.path.insert(0, str(EXAMPLES))
import qr_distance
from qr_photo_capture import FrameReader, capture_photos


RULER_CM = (23, 26, 30, 33)
TARGET = "RACKA_JH32"


@unittest.skipIf(cv2 is None, "Photo capture requires OpenCV and NumPy")
class RulerPhotoTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.photos = Path(temporary.name) / "session"
        self.photos.mkdir()

    def take(self, images, stop_after=None):
        requested = []
        captured = []

        def position(prompt):
            self.assertEqual(len(requested), len(captured))
            cm = RULER_CM[len(requested)]
            self.assertIn(str(cm), prompt)
            if len(requested) == stop_after:
                return "q"
            requested.append(cm)
            return ""

        def read():
            self.assertEqual(len(requested), len(captured) + 1)
            cm = requested[-1]
            captured.append(cm)
            return images[cm], {"frame_id": "optical", "stamp": [12345, cm]}

        with contextlib.redirect_stdout(io.StringIO()):
            return capture_photos(self.photos, read, prompt=position)

    def fit(self, *options):
        return subprocess.run([sys.executable, str(EXAMPLES / "qr_photo_fit.py"), str(self.photos), *options],
                              capture_output=True, text=True, timeout=30)

    def test_capture_plain_frames_and_zip(self):
        images = {cm: np.full((75, 100, 3), cm, np.uint8) for cm in RULER_CM}
        archive = self.take(images)
        with ZipFile(archive) as packed:
            entries = json.loads(packed.read("manifest.json"))["photos"]
            self.assertEqual([e["distance_cm"] for e in entries], list(RULER_CM))
            self.assertEqual(set(packed.namelist()), {"manifest.json", *(f"{cm}cm.png" for cm in RULER_CM)})
            for cm, e in zip(RULER_CM, entries):
                self.assertEqual((e["width"], e["height"], e["frame_id"], e["stamp"]), (100, 75, "optical", [12345, cm]))
                raw = (self.photos / e["image"]).read_bytes()
                self.assertEqual(packed.read(e["image"]), raw)
                pixels = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_UNCHANGED)
                np.testing.assert_array_equal(pixels, images[cm])

    def test_quit_keeps_first_photo(self):
        self.assertIsNone(self.take({23: np.zeros((96, 128, 3), np.uint8)}, stop_after=1))
        self.assertTrue((self.photos / "23cm.png").is_file())
        self.assertFalse((self.photos / "26cm.png").exists())
        self.assertFalse((self.photos / "photos.zip").exists())

    def test_frame_reader_discards_old_exposure(self):
        reader = FrameReader.__new__(FrameReader)
        clock = SimpleNamespace(now=lambda: SimpleNamespace(nanoseconds=1_000_000_500))
        reader.node = SimpleNamespace(get_clock=lambda: clock)
        reader.topic = "/camera/image_raw"
        reader.bridge_error = ValueError
        reader.bridge = SimpleNamespace(imgmsg_to_cv2=lambda msg, desired_encoding: msg.pixel)
        def message(ns):
            header = SimpleNamespace(stamp=SimpleNamespace(sec=1, nanosec=ns), frame_id="optical")
            return SimpleNamespace(header=header, encoding="mono8", pixel=np.array([[ns%255]], np.uint8))
        reader.message = message(498)
        incoming = iter(message(ns) for ns in (499, 500, 501))
        reader.spin_once = lambda node, timeout_sec: reader._receive(next(incoming))
        frame, meta = reader.read_frame()
        self.assertEqual(meta["stamp"], [1, 501])
        self.assertEqual(int(frame[0, 0]), 501 % 255)

    def test_decode_actual_pngs_and_fit_one_observation_per_distance(self):
        if not hasattr(cv2, "QRCodeEncoder_create"):
            self.skipTest("OpenCV QR encoder unavailable")
        modules = cv2.QRCodeEncoder_create().encode(TARGET)
        ys, xs = np.where(modules == 0)
        code = modules[ys.min():ys.max()+1, xs.min():xs.max()+1]
        images = {}
        for cm in RULER_CM:
            span = 3360 // cm
            frame = np.full((480, 640), 255, np.uint8)
            frame[160:160+span, 240:240+span] = cv2.resize(code, (span, span), interpolation=cv2.INTER_NEAREST)
            images[cm] = cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR)
        self.take(images)
        result = self.fit()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        model = qr_distance.load_model(self.photos / "model.json")
        self.assertEqual(model["text"], TARGET)
        for cm, p in zip(RULER_CM, model["points"]):
            self.assertEqual(p["distance_cm"], cm)
            self.assertAlmostEqual(p["width_px"], 3360/cm, delta=3)
            self.assertAlmostEqual(p["height_px"], 3360/cm, delta=3)
            if "pixel_widths" in p:
                self.assertEqual(len(p["pixel_widths"]), 1)

    def test_unreadable_report_and_manual_corners(self):
        images = {cm: np.zeros((240, 320, 3), np.uint8) for cm in RULER_CM}
        self.take(images)
        result = self.fit()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("23cm.png", result.stdout + result.stderr)
        self.assertFalse((self.photos / "model.json").exists())
        corners = {}
        for cm in RULER_CM:
            w, h = 1152/cm, 1104/cm
            corners[f"{cm}cm.png"] = [[60, 70], [60+w, 70], [60+w, 70+h], [60, 70+h]]
        labels = self.photos / "corners.json"
        labels.write_text(json.dumps(corners))
        result = self.fit("--corners", str(labels), "--text", TARGET)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        model = qr_distance.load_model(self.photos / "model.json")
        self.assertEqual(model["text"], TARGET)
        self.assertEqual([p["distance_cm"] for p in model["points"]], list(RULER_CM))
        for cm, p in zip(RULER_CM, model["points"]):
            self.assertAlmostEqual(p["width_px"], 1152/cm)
            self.assertAlmostEqual(p["height_px"], 1104/cm)

    def test_refit_old_photo_batch_with_or_without_manifest(self):
        marks = (20, 24, 28, 32)
        entries, corners = [], {}
        for cm in marks:
            name, px = f"{cm}cm.png", 1800/cm
            cv2.imwrite(str(self.photos / name), np.zeros((240, 320), np.uint8))
            corners[name] = [[20, 20], [20+px, 20], [20+px, 20+px], [20, 20+px]]
            entries.append(dict(distance_cm=cm, image=name, width=320, height=240, frame_id="optical"))
        labels = self.photos / "corners.json"
        labels.write_text(json.dumps(corners))
        for with_manifest in (False, True):
            with self.subTest(manifest=with_manifest):
                if with_manifest:
                    (self.photos / "manifest.json").write_text(json.dumps({"photos": entries}))
                result = self.fit("--corners", str(labels), "--text", TARGET)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                restored = qr_distance.load_model(self.photos / "model.json")
                self.assertEqual([cm for cm, _ in restored["width_anchors"]], list(marks))
                self.assertEqual([c["distance_cm"] for c in restored["checks"]], [24, 28])


if __name__ == "__main__":
    unittest.main()

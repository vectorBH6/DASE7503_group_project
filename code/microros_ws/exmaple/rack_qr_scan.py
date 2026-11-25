#!/usr/bin/env python3
"""货架二维码闭环对接。在架前摆正车头，运行 rack_qr_scan.py simulate 或 run --help。"""

import importlib.util
import itertools
import json
import math
import re
import tempfile
import time
import uuid
from pathlib import Path


class VisionTimeout(RuntimeError):
    """The camera did not return a stable matching observation in time."""

    def __init__(self, message, *, can_search=True):
        super().__init__(message)
        self.can_search = can_search


def rotated(x, y, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return c*x - s*y, s*x + c*y


def _find_rack(mission, key):
    expected = "RACK" + key
    initial = mission.pose()[2]
    blocked = []
    for degrees in (0, 30, -30):
        if degrees:
            yaw = initial + math.radians(degrees)
            if not mission.field.turn_clear(mission.pose(), yaw, mission.obstacles, mission.robot.carrying):
                blocked.append(degrees)
                mission.log("qr_view_blocked", rack=key, relative_deg=degrees)
                continue
            mission.face(yaw)
        mission.log("qr_search_view", rack=key, relative_deg=degrees)
        try:
            sample = mission.vision.observe(expected, timeout=mission.task["qr_timeout_s"], metric=True)
        except VisionTimeout as exc:
            if not exc.can_search:
                raise
            if degrees:
                mission.face(initial)
            continue
        if not re.fullmatch(expected + r"_[A-Za-z0-9]{4}", sample["text"]):
            raise RuntimeError(f"期望 {expected}，实际读到 {sample['text']}")
        return sample, mission.pose()
    detail = f"，净空不足跳过的角度 {blocked}" if blocked else ""
    raise RuntimeError(f"搜索结束，仍未读到 {expected}{detail}")


def _rack_error(sample, observed_yaw, rack_yaw, offset):
    # Rotate the observed tag vector first. The calibrated offset is in the
    # aligned rack frame, even when the camera observed the tag from the side.
    x, y = rotated(sample["x"], sample["y"], observed_yaw - rack_yaw)
    error = x - offset[0], y - offset[1]
    if not all(math.isfinite(v) for v in error):
        raise ValueError("二维码定位坐标无效")
    return error


def _step(mission, key, forward, left):
    limit = mission.task["max_visual_step_m"]
    forward, left = (max(-limit, min(limit, v)) for v in (forward, left))
    x, y, yaw = mission.pose()
    dx, dy = rotated(forward, left, yaw)
    # Only an aligned, longitudinal approach can enter the target's mapped
    # footprint. Lateral corrections keep the target in the obstacle set.
    ignore = key if not left else None
    if not mission.field.segment_clear((x, y), (x+dx, y+dy), mission.obstacles,
                                       mission.robot.carrying, ignore, yaw=yaw):
        raise RuntimeError(f"{key} 架前修正路径净空不足")
    mission.robot.move(forward, left, 0., precision=True)


def scan_and_approach(mission, key):
    """Scan from rest. Return the measured remaining travel at the visual handoff."""
    task = mission.task
    if not mission.cfg["robot"]["imu_heading"]:
        raise ValueError("二维码闭环对接需要开启 robot.imu_heading")
    pick = mission.field.pickup(key)
    axis = pick[2]
    offset = task["rack_tag_at_pickup_m"].get(key, task["tag_at_pickup_m"])
    if offset is None:
        raise ValueError(f"缺少货架 {key} 的实测对接偏移，请先运行 calibrate-dock")
    sample, observed = _find_rack(mission, key)
    pinned = sample["text"]
    mission.vision.evidence(sample)
    error = _rack_error(sample, observed[2], axis, offset)
    dx, dy = rotated(*error, axis)
    correction = (pick[0]-observed[0]-dx, pick[1]-observed[1]-dy)
    if math.hypot(*correction) > task["max_map_correction_m"]:
        raise RuntimeError(f"{key} 视觉位置与地图相差过大 {correction}，请检查安装和场地坐标")
    mission.shift[0] += correction[0]
    mission.shift[1] += correction[1]
    mission.log("qr_map_fix", text=pinned, correction_m=correction, pose=mission.pose())

    observed_angle = math.remainder(observed[2] - axis, math.tau)
    side_view = abs(observed_angle) > math.radians(task["axis_deadband_deg"])
    mission.face(axis, at_rack=True)
    handoff, tol = task["handoff_m"], task["dock_tolerance_m"]
    for _ in range(task["max_iterations"]):
        mission.face(axis, correction=True, at_rack=True)
        if not side_view:
            # Every forward step needs a fresh, head-on fix of this exact rack.
            sample = mission.vision.observe(pinned, timeout=task["qr_timeout_s"], metric=True)
            if sample["text"] != pinned:
                raise RuntimeError(f"已锁定 {pinned}，实际读到 {sample['text']}")
            error = _rack_error(sample, mission.pose()[2], axis, offset)
        pose = mission.pose()
        forward, left = rotated(*error, axis-pose[2])
        measured = {}
        if not side_view and getattr(mission.vision, "range_model", None) is not None:
            from qr_distance import estimate_sample_cm
            try:
                measured["vehicle_gap_cm"] = estimate_sample_cm(mission.vision.range_model, sample,
                                                               mission.vision.config)
            except ValueError:
                pass  # No comparable ruler sample for this view.
        mission.log("dock_error", text=pinned, forward_m=forward, left_m=left,
                    handoff_m=handoff, pose=pose, **measured)
        staging = mission.field.rack_staging.get(key, mission.field.staging)
        if (forward < handoff-0.045 or forward > staging+task["max_map_correction_m"]
                or abs(left) > task["max_map_correction_m"]):
            raise RuntimeError("视觉对接超出已标定的接近范围")
        at_handoff = abs(forward-handoff) <= tol
        # Before advancing, reserve clearance for the lateral projection of the
        # remaining travel at the measured heading error.
        lateral_drift = abs((forward-handoff) * math.sin(pose[2]-axis))
        lateral_limit = tol if at_handoff else max(tol / 2, tol-lateral_drift)
        if abs(left) > lateral_limit:
            _step(mission, key, 0., left)
        elif not side_view:
            if at_handoff:
                return forward
            _step(mission, key, forward-handoff, 0.)
        # A side fix may guide one bounded strafe after restoring the IMU
        # heading. The next iteration must see the locked tag straight ahead.
        side_view = False
    raise RuntimeError("二维码对接未在限定步数内收敛")


DEFAULT_VISION = {
    "image_topic": "/camera/image_raw",
    "info_topic": "/camera/camera_info",
    "qr_side_m": 0.040,  # Printed code (outside edges of the black modules), excluding the white margin.
    "qr_side_overrides_m": {},
    "intrinsics": None,  # width, height, fx, fy, cx, cy, distortion_model, distortion
    "mount": {"forward_m": None, "left_m": None, "height_m": None,
              "yaw_left_deg": None, "pitch_down_deg": None, "roll_deg": None},
    "stable_frames": 3,
    "max_age_s": 0.75,
    "min_span_px": 16.0,
    "max_reprojection_px": 1.5,
    "stability_m": 0.015,
}


class VisionCalibrationError(RuntimeError):
    """No calibrated metric transform is available for this image."""


def decode_finders(gray, cv, np, detector, wechat=None):
    """Use the three measured 5-module finder rings when the surrounding quiet zone is clipped."""
    # Bright ring candidates. Each white 5x5 square encloses a dark 3x3 square.
    block = max(9, min(101, (min(gray.shape) // 12) | 1))
    binary = cv.adaptiveThreshold(gray, 255, cv.ADAPTIVE_THRESH_MEAN_C, cv.THRESH_BINARY, block, 8)
    contours, hierarchy = cv.findContours(binary, cv.RETR_TREE, cv.CHAIN_APPROX_SIMPLE)
    if hierarchy is None:
        return []
    rings = []
    for contour, links in zip(contours, hierarchy[0]):
        area = -cv.contourArea(contour, oriented=True)
        child = links[2]
        if child < 0 or area < 55 or not 0.21 < cv.contourArea(contours[child]) / area < 0.54:
            continue
        quad = cv.approxPolyDP(contour, .025 * cv.arcLength(contour, True), True)
        if len(quad) == 4 and cv.isContourConvex(quad):
            rings.append((area, quad.reshape(4, 2).astype(float)))
    rings.sort(key=lambda entry: -entry[0])
    signs = np.array([[-1., -1.], [1., -1.], [1., 1.], [-1., 1.]])
    labels = []
    for group in itertools.combinations(rings[:14], 3):
        if group[0][0] > 3.5 * group[-1][0]:
            continue
        polygons = np.array([item[1] for item in group])
        centers = polygons.mean(axis=1)
        opposite = [np.linalg.norm(centers[(i+1)%3] - centers[(i+2)%3]) for i in range(3)]
        tl = int(np.argmax(opposite))
        tr, bl = (tl+1)%3, (tl+2)%3
        ab, ac = centers[tr] - centers[tl], centers[bl] - centers[tl]
        cross = ab[0]*ac[1] - ab[1]*ac[0]
        if abs(cross) < 4 or np.dot(ab, ac) ** 2 > .35 * np.dot(ab, ab) * np.dot(ac, ac):
            continue
        if cross < 0:
            tr, bl, ab, ac = bl, tr, ac, ab
        basis = np.stack((ab, ac), axis=1)
        local = (polygons - centers[:, None, :]) @ np.linalg.inv(basis).T
        order = (local @ signs.T).argmax(axis=1)
        if any(len(set(row)) != 4 for row in order):
            continue
        observed = np.concatenate([polygons[i, order[i]] for i in (tl,tr,bl)])
        sx = np.ptp(local[[tl,tr],:,0], axis=1).mean()
        sy = np.ptp(local[[tl,bl],:,1], axis=1).mean()
        dim_est = 7 + 2.5 * (1/sx + 1/sy)
        dim = max(21, 21 + 4 * round((dim_est-21)/4))
        if dim > 177 or abs(dim - dim_est) > 2.2:
            continue
        ideal = np.concatenate([np.array(center) + 2.5*signs for center in
                               ((3.5,3.5), (dim-3.5,3.5), (3.5,dim-3.5))])
        transform, _ = cv.findHomography(ideal, observed, 0)
        if transform is None:
            continue
        fitted = cv.perspectiveTransform(ideal[None], transform)[0]
        module_px = np.sqrt(group[-1][0]) / 5.
        if np.sqrt(np.mean(np.sum((fitted - observed)**2, axis=1))) > max(1., .23*module_px):
            continue
        outer = np.float32([[[0,0], [dim,0], [dim,dim], [0,dim]]])
        corners = cv.perspectiveTransform(outer, transform)
        if not np.isfinite(corners).all() or not cv.isContourConvex(corners[0]):
            continue
        if np.any(corners[0] < 0) or np.any(corners[0] >= [gray.shape[1], gray.shape[0]]):
            continue
        try:
            text, _ = detector.decode(gray, corners)
        except cv.error:
            continue
        if not text and wechat is not None:
            # Some OpenCV builds include the WeChat decoder. Decode just this
            # rectified candidate; the full-frame decoder does not localize corners.
            side = dim * 8
            target = np.float32([[0, 0], [side, 0], [side, side], [0, side]])
            warp = cv.getPerspectiveTransform(corners[0], target)
            roi = cv.warpPerspective(gray, warp, (side, side))
            roi = cv.copyMakeBorder(roi, 32, 32, 32, 32, cv.BORDER_CONSTANT, value=255)
            payloads, _ = wechat.detectAndDecode(roi)
            if len(payloads) == 1:
                text = payloads[0]
        if text:
            labels.append((text, corners[0]))
    return labels


class Vision:
    def __init__(self, config, log, node, robot, run_dir):
        import cv2
        import numpy as np
        from cv_bridge import CvBridge, CvBridgeError
        from rclpy.qos import QoSProfile, ReliabilityPolicy
        from sensor_msgs.msg import CameraInfo, Image

        self.config = {**DEFAULT_VISION, **config["vision"]}
        self.cv, self.np, self.bridge = cv2, np, CvBridge()
        self.bridge_error = CvBridgeError
        self.log, self.node, self.robot = log, node, robot
        self.run_dir = Path(run_dir)
        self.image = self.info = None
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        node.create_subscription(Image, self.config["image_topic"], self._image, qos)
        node.create_subscription(CameraInfo, self.config["info_topic"], self._info, qos)
        self.project_reader = None
        reader_path = (Path(__file__).resolve().parent.parent.parent / "QR_scan_picture" /
                       "DASE7503_QR_Vision_single" / "qr_reader.py")
        if reader_path.is_file():
            spec = importlib.util.spec_from_file_location("mission_qr_reader", reader_path)
            reader = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(reader)
            except ImportError:
                pass
            else:
                self.project_reader = reader.read_labels
        self.detector = cv2.QRCodeDetector() if self.project_reader is None else None
        wechat = getattr(cv2, "wechat_qrcode_WeChatQRCode", None)
        self.wechat = wechat() if wechat is not None and self.detector is not None else None
        self.contrast = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(12, 12))
        for param in ("qr_side_m", "max_age_s", "min_span_px", "max_reprojection_px", "stability_m"):
            value = self.config[param]
            if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
                raise ValueError(f"vision.{param} 须为正的有限数")
        if type(self.config["stable_frames"]) is not int or self.config["stable_frames"] < 2:
            raise ValueError("vision.stable_frames 至少为 2")
        overrides = self.config["qr_side_overrides_m"]
        if (not isinstance(overrides, dict) or
                any(not re.fullmatch(r"START|END|RACK[A-D]", key) or type(side) not in (int,float)
                    or not math.isfinite(side) or side <= 0 for key,side in overrides.items())):
            raise ValueError("qr_side_overrides_m 需要有效的木桩或货架编号及实测码边长（米）")
        self.log("vision_ready", decoder="zxing-cpp" if self.project_reader else "OpenCV")

    def _image(self, msg):
        self.image = msg

    def _info(self, msg):
        self.info = msg

    def _labels(self, gray):
        if self.project_reader is not None:
            labels, _ = self.project_reader(gray)
            return [(item.text, item.corners) for item in labels]
        ok, texts, groups, _ = self.detector.detectAndDecodeMulti(gray)
        if ok and any(texts):
            return [(text, corners) for text, corners in zip(texts, groups) if text]
        text, corners, _ = self.detector.detectAndDecode(gray)
        if text and corners is not None:
            return [(text, corners.reshape(4, 2))]
        return decode_finders(gray, self.cv, self.np, self.detector, self.wechat)

    @staticmethod
    def _matches(expected, text):
        if not re.fullmatch(r"START|END|RACK[A-D]_[A-Za-z0-9]{4}", text):
            return False
        if expected == "RACK":
            return text.startswith("RACK")
        if re.fullmatch(r"RACK[A-D]", expected):
            return text.startswith(expected + "_")
        return text == expected

    def _mount(self):
        np = self.np
        mount = self.config.get("mount") or {}
        fields = ("forward_m", "left_m", "height_m", "yaw_left_deg", "pitch_down_deg", "roll_deg")
        missing = [key for key in fields if type(mount.get(key)) not in (int, float)
                   or not math.isfinite(mount[key])]
        if missing:
            raise VisionCalibrationError("请实测并填写 vision.mount." + " / ".join(missing))
        translation = np.array([mount[key] for key in fields[:3]], dtype=float)
        yaw, pitch, roll = (math.radians(mount[key]) for key in fields[3:])
        cy, sy = math.cos(yaw), math.sin(yaw)
        cp, sp = math.cos(pitch), math.sin(pitch)
        cr, sr = math.cos(roll), math.sin(roll)
        rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
        ry = np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
        rx = np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]])
        # Optical axes right/down/forward -> level vehicle axes forward/left/up.
        optical = np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]])
        return translation, rz @ ry @ rx @ optical

    def _intrinsics(self, msg):
        np = self.np
        cal = self.config.get("intrinsics")
        if cal is None:
            info = self.info
            if info is None or info.k[0] <= 0:
                raise VisionCalibrationError("等待已标定的 CameraInfo，或填写 vision.intrinsics")
            if info.header.frame_id != msg.header.frame_id or max(info.binning_x, info.binning_y) > 1:
                raise VisionCalibrationError("CameraInfo 的光学坐标系或分箱与原图不匹配")
            roi = info.roi
            if (roi.x_offset or roi.y_offset or roi.width not in (0, msg.width)
                    or roi.height not in (0, msg.height)):
                raise VisionCalibrationError("裁剪的 CameraInfo 需要当前画幅的内参")
            size = (info.width, info.height)
            matrix = np.array(info.k, dtype=float).reshape(3, 3)
            distortion, model = info.d, info.distortion_model
        else:
            try:
                size = (cal["width"], cal["height"])
                matrix = np.array([[cal["fx"], 0.0, cal["cx"]], [0.0, cal["fy"], cal["cy"]],
                                   [0.0, 0.0, 1.0]], dtype=float)
                distortion, model = cal["distortion"], cal["distortion_model"]
            except (TypeError, KeyError, ValueError) as exc:
                raise VisionCalibrationError(f"vision.intrinsics 参数无效：{exc}") from exc
        if size != (msg.width, msg.height):
            raise VisionCalibrationError(f"标定分辨率 {size} 与原图 {msg.width}×{msg.height} 不同")
        try:
            dist = np.asarray(distortion, dtype=float).reshape(-1)
        except (TypeError, ValueError) as exc:
            raise VisionCalibrationError("畸变参数无效") from exc
        if (model not in ("plumb_bob", "rational_polynomial")
                or len(dist) not in (0, 4, 5, 8, 12, 14)
                or not np.isfinite(dist).all() or not np.isfinite(matrix).all()
                or min(matrix[0, 0], matrix[1, 1]) <= 0
                or not np.allclose(matrix[2], [0, 0, 1])):
            raise VisionCalibrationError("需要有效的针孔内参与 OpenCV 支持的畸变系数")
        return matrix, dist if len(dist) else None

    def _pose(self, corners, msg, mount, side_m=None):
        np, cv = self.np, self.cv
        matrix, dist = self._intrinsics(msg)
        polygon = corners.astype(np.float32)
        lengths = np.linalg.norm(corners - np.roll(corners, 1, axis=0), axis=1)
        span = abs(cv.contourArea(polygon)) / max(1.0, lengths.max())
        if not cv.isContourConvex(polygon) or span < self.config["min_span_px"]:
            raise ValueError("二维码过小或投影过扁")
        half = 0.5 * (self.config["qr_side_m"] if side_m is None else side_m)
        # Code-local axes right/down. Generic IPPE returns both planar pose hypotheses.
        square = np.array([[-half, -half, 0], [half, -half, 0], [half, half, 0], [-half, half, 0]])
        _, rvecs, tvecs, _ = cv.solvePnPGeneric(square, corners, matrix, dist, flags=cv.SOLVEPNP_IPPE)
        poses = []
        for rv, tv in zip(rvecs, tvecs):
            rotation, _ = cv.Rodrigues(rv)
            if not np.isfinite(tv).all() or np.min((square @ rotation.T + tv.ravel())[:, 2]) <= 0:
                continue
            projected = cv.projectPoints(square, rv, tv, matrix, dist)[0].reshape(4, 2)
            residual = float(np.sqrt(np.mean(np.sum((projected - corners)**2, axis=1))))
            if math.isfinite(residual) and residual <= self.config["max_reprojection_px"]:
                poses.append((residual, tv.reshape(3)))
        if not poses:
            raise ValueError("没有通过正深度与重投影检查的二维码位姿")
        poses.sort(key=lambda p: p[0])
        err, center = poses[0]
        # A symmetric square can have two plausible tilts. Use its center only when
        # both plausible answers agree in translation to within our stability budget.
        if len(poses) > 1 and poses[1][0] - err < 0.5:
            if np.linalg.norm(center - poses[1][1]) > self.config["stability_m"]:
                raise ValueError("平面位姿有歧义，两个候选中心不一致")
        offset, rotation = mount
        x, y, z = (offset + rotation @ center).tolist()
        return {"x": x, "y": y, "z": z, "bearing_rad": math.atan2(y, x),
                "camera_xyz_m": center.tolist(), "reprojection_px": err, "span_px": float(span),
                "fx": float(matrix[0, 0]), "fy": float(matrix[1, 1])}

    def ready_metric(self):
        """Check actual image resolution and calibration while the chassis is still at START."""
        self._mount()
        self.range_model = None
        try:
            from qr_distance import DEFAULT_MODEL, load_model
        except ImportError:
            pass  # The optional 3/8/13 cm ruler check is deployed separately.
        else:
            if DEFAULT_MODEL.is_file():
                try:
                    self.range_model = load_model(DEFAULT_MODEL)
                except (OSError, TypeError, ValueError, KeyError) as exc:
                    self.log("range_model_skipped", reason=str(exc))
        start = self.node.get_clock().now().nanoseconds
        deadline = time.monotonic() + 5
        reason = "没有收到新图像"
        while time.monotonic() < deadline:
            self.robot.wait(0.02)
            if self.image is None:
                continue
            stamp = self.image.header.stamp
            if stamp.sec * 1_000_000_000 + stamp.nanosec <= start:
                continue
            try:
                self._intrinsics(self.image)
                return
            except VisionCalibrationError as exc:
                reason = str(exc)
        raise VisionCalibrationError(f"相机未就绪：{reason}")

    def observe(self, expected, timeout=8.0, metric=True):
        """Observe only frames exposed after entry. Caller stops the vehicle before calling."""
        np = self.np
        start_ns = self.node.get_clock().now().nanoseconds
        deadline = time.monotonic() + timeout
        mount = self._mount() if metric else None
        last_stamp = start_ns
        last_decoded_ns = None
        streak, frames, seen = [], 0, set()
        reason, calibration_error = "未收到新图像", None
        frame = None
        while time.monotonic() < deadline:
            self.robot.wait(0.02)
            msg = self.image
            if msg is None:
                continue
            stamp = msg.header.stamp
            ns = stamp.sec * 1_000_000_000 + stamp.nanosec
            age = (self.node.get_clock().now().nanoseconds - ns) * 1e-9
            if ns <= last_stamp or not 0 <= age <= self.config["max_age_s"]:
                continue
            last_stamp = ns
            frames += 1
            try:
                frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
                gray = self.cv.cvtColor(frame, self.cv.COLOR_BGR2GRAY)
                labels = self._labels(gray)
                if not any(self._matches(expected, text) for text, _ in labels):
                    labels = labels + self._labels(self.contrast.apply(gray))
                last_decoded_ns = ns
                seen.update(text for text, _ in labels if self._matches(text, text))
                matches = [(text, pts) for text, pts in labels if self._matches(expected, text)]
                if len(matches) != 1:
                    raise ValueError("未读到目标" if not matches else "同一目标有多个二维码")
                text, points = matches[0]
                corners = np.asarray(points, dtype=float).reshape(4, 2)
                if not np.isfinite(corners).all():
                    raise ValueError("无效二维码角点")
                sample = {"text": text, "corners": corners.tolist(), "width": msg.width,
                          "height": msg.height, "stamp": [stamp.sec, stamp.nanosec],
                          "frame_id": msg.header.frame_id, "x": None, "y": None, "z": None,
                          "bearing_rad": None, "reprojection_px": None}
                if metric:
                    side = self.config["qr_side_overrides_m"].get(text.split("_")[0], self.config["qr_side_m"])
                    sample.update(self._pose(corners, msg, mount, side))
                    sample["qr_side_m"] = side
                    calibration_error = None
            except VisionCalibrationError as exc:
                if self.config.get("intrinsics") is not None:
                    raise
                reason, calibration_error = str(exc), exc
                streak.clear()
                continue
            except (ValueError, self.bridge_error, self.cv.error, RuntimeError) as exc:
                reason = str(exc)
                streak.clear()
                continue
            still_fresh = (self.node.get_clock().now().nanoseconds - ns) * 1e-9 <= self.config["max_age_s"]
            if not still_fresh or time.monotonic() >= deadline:
                reason = "解码后图像已超时"
                streak.clear()
                continue
            center = corners.mean(axis=0)
            disagreement = any(prev["text"] != text or
                               np.linalg.norm(center - np.mean(prev["corners"], axis=0)) > 15
                               for prev in streak)
            if metric:
                disagreement |= any(math.dist([prev[k] for k in ("x", "y", "z")],
                                              [sample[k] for k in ("x", "y", "z")])
                                    > self.config["stability_m"] for prev in streak)
            if disagreement:
                streak.clear()
            streak.append(sample)
            reason = "等待连续、位置一致的目标帧"
            if len(streak) >= self.config["stable_frames"]:
                sample["stable_count"] = len(streak)
                sample["observations"] = [{"stamp": s["stamp"], "x": s["x"], "y": s["y"],
                                           "z": s["z"], "reprojection_px": s["reprojection_px"]} for s in streak]
                self.log("vision_observation", expected=expected, frames=frames, **sample)
                sample["_image"] = frame.copy()
                return sample
        reason = f"{expected}：{reason}；新图 {frames} 帧，已见 {', '.join(sorted(seen)) or '无'}"
        self.log("vision_timeout", expected=expected, frames=frames, seen=sorted(seen), reason=reason)
        if frame is not None:
            path = self.run_dir / "diagnostics" / f"{expected}_{time.time_ns()}.png"
            path.parent.mkdir(parents=True, exist_ok=True)
            if not self.cv.imwrite(str(path), frame):
                self.log("vision_diagnostic_write_failed", path=str(path))
        if calibration_error is not None:
            raise VisionCalibrationError(reason)
        if (last_decoded_ns is None or
                (self.node.get_clock().now().nanoseconds - last_decoded_ns) * 1e-9 > self.config["max_age_s"]):
            raise VisionTimeout(f"相机没有可用的新画面。{reason}", can_search=False)
        if any(self._matches(expected, label) for label in seen):
            raise VisionTimeout(f"目标已出现，但未取得稳定观测。{reason}", can_search=False)
        raise VisionTimeout(reason)

    def evidence(self, sample):
        """Save paired competition evidence, plus numeric diagnostics for its exact source frame."""
        cv, np = self.cv, self.np
        text = sample["text"]
        if not self._matches(text, text) or "_image" not in sample:
            raise ValueError("缺少有效的码文或原图")
        frame = sample["_image"].copy()
        points = np.rint(sample["corners"]).astype(np.int32)
        cv.polylines(frame, [points], True, (20, 210, 65), 2, cv.LINE_AA)
        frame = cv.copyMakeBorder(frame, 44, 0, 0, 0, cv.BORDER_CONSTANT, value=(250, 250, 250))
        cv.putText(frame, text, (12, 31), cv.FONT_HERSHEY_SIMPLEX, 0.95, (25, 25, 25), 2, cv.LINE_AA)
        directory = self.run_dir / "evidence"
        directory.mkdir(parents=True, exist_ok=True)
        stem = f"{time.time_ns()}_{text}_{uuid.uuid4().hex[:8]}"
        paths = [directory / (stem + ext) for ext in (".png", ".json", ".txt")]
        metadata = {key: value for key, value in sample.items() if key != "_image"}
        with tempfile.TemporaryDirectory(dir=directory) as tmp:
            stage = [Path(tmp) / path.name for path in paths]
            if not cv.imwrite(str(stage[0]), frame):
                raise OSError(f"二维码截图写入失败 {paths[0]}")
            stage[1].write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
            stage[2].write_text(text + "\n", encoding="ascii")
            published = []
            try:
                for source, target in zip(stage, paths):
                    source.replace(target)
                    published.append(target)
            except OSError:
                for target in published:
                    target.unlink(missing_ok=True)
                raise
        self.log("vision_evidence", text=text, image=str(paths[0]), metadata=str(paths[1]),
                 text_file=str(paths[2]))
        return str(paths[0]), str(paths[2])


def main(argv=None):
    import argparse
    import signal

    import rack_mission as rm

    parser = argparse.ArgumentParser(
        description="在货架前静止起步，使用二维码和 IMU 对正并前进到进叉前的视觉交接位。")
    commands = parser.add_subparsers(dest="mode", required=True)
    for mode in ("run", "simulate"):
        command = commands.add_parser(mode, help="实车对接" if mode == "run" else "离线模拟")
        command.add_argument("--target", required=True, help="选择 A/B/C/D，例如 B 或 RACKB")
        command.add_argument("--config", type=Path, required=mode == "run", help="场地与相机标定 JSON")
        command.add_argument("--no-lidar", action="store_true", help="在已清空的架前区域使用地图、IMU 和二维码对接")
        command.add_argument("--output", type=Path, default=Path("mission_runs"), help="调试日志的上级目录")
        command.add_argument("--pose", type=float, nargs=3, metavar=("X_M", "Y_M", "YAW_DEG"),
                             help="实测车体中心的场地坐标和朝向（度），默认使用指定货架的架前接近位")
    args = parser.parse_args(argv)
    key = args.target.upper().removeprefix("RACK")
    if key not in ("A", "B", "C", "D"):
        parser.error("--target 应为 A/B/C/D 中的一个或 RACKA～RACKD")
    simulate = args.mode == "simulate"
    signal.signal(signal.SIGTERM, rm.interrupt_mission)
    if hasattr(signal, "SIGHUP"):
        signal.signal(signal.SIGHUP, rm.interrupt_mission)
    cfg = rm.load_config(args.config, no_lidar=args.no_lidar)
    field = rm.Field(cfg["field"], cfg["robot"])
    args.output.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%d_%H%M%S_")+"rack_qr_"+args.mode+"_",
                                      dir=args.output))
    print(f"本次调试目录：{directory.resolve()}", flush=True)
    log = rm.RunLog(directory, dock_debug=True)
    log.field_cfg = cfg["field"]
    robot = mission = node = ros = None
    try:
        if args.pose is None:
            pose = field.approach(key)
        else:
            x, y, deg = args.pose
            pose = rm._field_vector((x, y, math.radians(deg)), 3, "--pose")
        field.start = pose
        cfg["field"]["start_pose"] = list(pose)
        print(f"按{'目标架前默认位' if args.pose is None else '指定摆车位'}建立 IMU 基准："
              f"x={pose[0]:.3f} m，y={pose[1]:.3f} m，车头={math.degrees(pose[2]):.1f}°",
              flush=True)
        (directory/"config.json").write_text(
            json.dumps(cfg, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
        rm.validate_task(cfg, key, simulate)
        if not field.segment_clear(pose, pose, field.racks, yaw=pose[2]):
            raise ValueError("摆车位与场界、木桩或货架的净空不足，请核对 --pose")
        log("plan", order=[key], simulated=simulate, start_pose=pose, lidar_enabled=not args.no_lidar)
        if simulate:
            robot = rm.SimRobot(cfg, log)
            vision = rm.SimVision(field, cfg, robot, log)
        else:
            import rclpy
            from rclpy.signals import SignalHandlerOptions

            rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
            ros = rclpy
            node = ros.create_node("rack_qr_scan")
            robot = rm.Robot(cfg, log, node, require_lidar=not args.no_lidar)
            vision = rm.Vision(cfg, log, node, robot, directory)
        mission = rm.Mission(cfg, field, robot, vision, log)
        robot.ready(require_servo=False)
        vision.ready_metric()
        clock = getattr(robot, "clock", time.monotonic)
        robot.deadline = clock() + cfg["task"]["time_limit_s"]
        mission.stage_at("扫码对接", rack=key)
        remaining = rm.scan_and_approach(mission, key)
        mission.stage_at("到达视觉交接位，停车", rack=key, remaining_m=round(remaining, 4))
        return 0
    except (KeyboardInterrupt, Exception) as exc:
        log("failed", stage=mission.stage if mission else "准备", error_type=type(exc).__name__,
            reason=str(exc) or type(exc).__name__)
        return 130 if isinstance(exc, KeyboardInterrupt) else 1
    finally:
        try:
            if robot is not None:
                robot.stop()
        finally:
            if node is not None:
                node.destroy_node()
            if ros is not None:
                ros.try_shutdown()
            log.stream.close()
            if mission is not None:
                log.map_svg(field)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(str(exc)) from None

#!/usr/bin/env python3
"""以车头固定标记为零点，用实测尺距标定二维码像素大小与距离的关系。"""

import argparse
from contextlib import contextmanager, nullcontext
import json
import math
from pathlib import Path
import select
from statistics import median
import sys
import tempfile
import time


@contextmanager
def range_camera(vision_config, run_dir, *, plain_text=False, preview=None):
    """Open one passive ROS image subscriber for the whole measuring session."""
    import rclpy
    from rack_mission import CameraWait
    from rack_qr_scan import Vision

    try:
        import zxingcpp
    except ImportError:
        zxingcpp = None

    class RulerVision(Vision):
        reference = None
        preview_after = 0.
        preview_stamp = None
        positioning = False
        outline_detector = None

        def _image(self, msg):
            super()._image(msg)
            if preview is None or time.monotonic() < self.preview_after:
                return
            self.preview_after = time.monotonic() + 0.14
            stamp = (msg.header.stamp.sec, msg.header.stamp.nanosec)
            age = (self.node.get_clock().now().nanoseconds - (stamp[0]*10**9+stamp[1])) / 1e9
            if self.preview_stamp == stamp or not 0 <= age <= self.config["max_age_s"]:
                return
            try:
                frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
            except (self.bridge_error, self.cv.error) as exc:
                preview.status(f"无法显示相机图像：{exc}")
                return
            self.preview_stamp = stamp
            preview.frame(frame, stamp)
            if self.positioning:
                if self.outline_detector is None:
                    self.outline_detector = self.cv.QRCodeDetector()
                try:
                    found, points = self.outline_detector.detect(frame)
                except self.cv.error:
                    return
                if found and points is not None:
                    preview.detection(stamp, points.reshape(4, 2).tolist())

        def read_label(self, expected, timeout=8.):
            sample = super().read_label(expected, timeout=timeout)
            if preview is not None:
                preview.frame(sample["_image"], sample["stamp"], corners=sample["corners"], text=sample["text"])
            try:
                apparent_side(sample)
            except ValueError:
                return sample
            self.reference = {key: sample[key] for key in ("text", "frame_id", "width", "height", "corners")}
            return sample

        def _labels(self, gray):
            if zxingcpp is None:
                return super()._labels(gray)
            # Include other decoded payloads so that the ROI retry cannot hide
            # a different code already visible in the full frame.
            labels = []
            for result in zxingcpp.read_barcodes(gray, formats=zxingcpp.BarcodeFormat.QRCode):
                p = result.position
                corners = [(v.x, v.y) for v in (p.top_left, p.top_right, p.bottom_right, p.bottom_left)]
                labels.append((result.text, self.np.asarray(corners, dtype=float)))
            return labels

        def _frame_labels(self, gray, expected):
            labels = super()._frame_labels(gray, expected)
            ref = self.reference
            if (labels or ref is None or not self._matches(expected, ref["text"])
                    or gray.shape != (ref["height"], ref["width"])
                    or self.image.header.frame_id != ref["frame_id"]):
                return labels
            # Ruler marks are sampled with the same paper. Retry a small region
            # around its last confirmed location on this *new* camera image.
            pts = self.np.asarray(ref["corners"])
            cx, cy = pts.mean(axis=0)
            half = min(96, max(40, math.ceil(1.5*self.np.ptp(pts, axis=0).max())))
            x0, y0 = max(0, round(cx)-half), max(0, round(cy)-half)
            roi = gray[y0:round(cy)+half, x0:round(cx)+half]
            up = self.cv.resize(roi, None, fx=3, fy=3, interpolation=self.cv.INTER_CUBIC)
            sharp = self.cv.addWeighted(up, 2.5, self.cv.GaussianBlur(up, (0, 0), 2), -1.5, 0)
            candidates = self._labels(sharp)
            if len(candidates) != 1:
                return labels
            text, points = candidates[0]
            if text != ref["text"]:
                return labels
            # Invert resize's pixel-centre mapping before measuring the black
            # square. Discard a code cut by the crop, including extrapolated corners.
            local = (self.np.asarray(points, dtype=float).reshape(4, 2) + 0.5)/3 - 0.5
            if not ((local >= 2).all() and (local < [roi.shape[1]-2, roi.shape[0]-2]).all()):
                return labels
            return [(text, local + [x0, y0])]

    vision_type = RulerVision
    if plain_text:
        class PaperVision(RulerVision):
            def read_label(self, expected, timeout=8.):
                self.target = expected
                # Vision uses its target argument in diagnostic filenames. Keep
                # arbitrary QR payloads (including URLs) out of filesystem paths.
                return super().read_label("paper_target", timeout=timeout)

            def _matches(self, expected, text):
                if expected == "paper_target":
                    if isinstance(self.target, tuple):
                        rack, paper = self.target
                        return text == paper or super()._matches(rack, text)
                    return text == self.target
                return text == expected

        vision_type = PaperVision

    rclpy.init(args=[])
    node = None
    try:
        node = rclpy.create_node("rack_qr_range")
        yield vision_type({"vision": vision_config}, lambda *args, **kwargs: None,
                          node, CameraWait(node), run_dir)
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()


def apparent_dimensions(sample):
    """Average opposing edge lengths in sensor pixels, plus the legacy area-based size."""
    corners = list(sample["corners"])
    width, height = sample["width"], sample["height"]
    if len(corners) != 4 or not all(
        math.isfinite(x) and math.isfinite(y) and 1 <= x < width-1 and 1 <= y < height-1
        for x, y in corners
    ):
        raise ValueError("请让二维码四角完整出现在画面内，并在边缘留出白边")
    cycle = corners[1:] + corners[:1]
    edges = [(bx-ax, by-ay) for (ax, ay), (bx, by) in zip(corners, cycle)]
    lengths = [math.hypot(dx, dy) for dx, dy in edges]
    crosses = [ax*by-ay*bx for (ax, ay), (bx, by) in zip(edges, edges[1:] + edges[:1])]
    if min(lengths) < 16 or not (min(crosses) > 0 or max(crosses) < 0):
        raise ValueError("二维码角点形状无效或过小，请检查图像")
    # This is an empirical size law for a *front-facing* target. A tilted
    # square's projected area corresponds to a different apparent size.
    if max(lengths) > 1.20 * min(lengths) or min(abs(c) / (lengths[i]*lengths[(i+1)%4])
                                                 for i, c in enumerate(crosses)) < 0.95:
        raise ValueError("二维码透视变形较大，请让纸面正对镜头再采样")
    twice_area = sum(ax*by-ay*bx for (ax, ay), (bx, by) in zip(corners, cycle))
    return (lengths[0]+lengths[2])/2, (lengths[1]+lengths[3])/2, math.sqrt(abs(twice_area)/2)


def apparent_side(sample):
    return apparent_dimensions(sample)[2]


def capture_stationary(vision, target, timeout_s=10.0):
    """Find three consistent ruler readings within one deadline, ignoring undecoded frames."""
    from rack_qr_scan import VisionTimeout

    if not math.isfinite(timeout_s) or timeout_s <= 0:
        raise ValueError("采样等待时间须为正数")
    deadline = time.monotonic() + timeout_s
    observations = []
    signature = None
    matched = 0
    last_stamp = None
    reason = "等待同一码的清晰画面"
    while time.monotonic() < deadline:
        remaining = deadline - time.monotonic()
        try:
            s = vision.read_label(target, timeout=remaining)
        except VisionTimeout as exc:
            reason += f"。最后一次等候：{exc}"
            break
        stamp = tuple(s["stamp"])
        if last_stamp is not None and stamp <= last_stamp:
            continue
        last_stamp = stamp
        matched += 1
        current = (s["text"], s["width"], s["height"], s["frame_id"])
        if signature is not None and current != signature:
            raise ValueError("采样中码文、分辨率或相机坐标系变化，请重采")
        try:
            w, h, side = apparent_dimensions(s)
        except ValueError as exc:
            reason = str(exc)
            observations.clear()
            continue
        signature = current
        target = s["text"]
        center = tuple(sum(axis)/4 for axis in zip(*s["corners"]))
        observations.append(dict(stamp=s["stamp"], corners=s["corners"], center_px=center,
                                 width_px=w, height_px=h, size_px=side))
        if len(observations) < 3:
            continue
        widths, heights, sizes = ([p[k] for p in observations] for k in ("width_px", "height_px", "size_px"))
        centered = all(math.dist(a["center_px"], b["center_px"]) <= max(3., 0.08*median(sizes))
                       for i, a in enumerate(observations) for b in observations[i+1:])
        if centered and all(max(v)-min(v) <= max(2., 0.03*median(v)) for v in (widths, heights, sizes)):
            return dict(text=s["text"], width=s["width"], height=s["height"], frame_id=s["frame_id"],
                        stamp=s["stamp"], observations=observations, corners=s["corners"],
                        pixel_widths=widths, pixel_heights=heights, pixel_sizes=sizes,
                        width_px=median(widths), height_px=median(heights), size_px=median(sizes),
                        _image=s["_image"])
        reason = "码心位置或像素宽高发生变化，请停稳并让码面正对镜头"
        observations.pop(0)
    raise ValueError(f"本次尺距读到目标 {matched} 帧，未凑齐 3 个位置和宽高一致的读数。{reason}")


DISTANCES_CM = (23, 26, 30, 33)
FOUR_POINT_LAYOUTS = (DISTANCES_CM, (20, 24, 28, 32))
THREE_PHOTO_LAYOUT = (23, 26, 30)
DISTANCE_LABEL = "、".join(map(str, DISTANCES_CM))
# Rebuild saved models using the same ruler marks that originally defined their fit.
ANCHORS_BY_LAYOUT = {
    **{layout: (layout[0], layout[-1]) for layout in FOUR_POINT_LAYOUTS},
    THREE_PHOTO_LAYOUT: (23, 30),
    (5, 10, 15, 25, 30): (5, 15, 30),
    (3, 8, 13): (3, 13),
}
CAMERA_FIELDS = ("width", "height", "frame_id")
DIMENSION_FIELDS = ("width_px", "height_px", "pixel_widths", "pixel_heights")
DEFAULT_MODEL = Path("qr_distance_runs/model.json")
# Older ruler layouts retain their original far-end allowance.
RACK_FAR_MARGIN_CM = 2.0
RACK_MAX_GAP_CM = 65.0


def rack_far_margin_cm(model):
    marks = tuple(cm for cm, _ in model.get("width_anchors", ()))
    if marks == DISTANCES_CM:
        return RACK_MAX_GAP_CM - marks[-1]
    return RACK_FAR_MARGIN_CM


def interpolate_distance(size_px, near, far):
    """Interpolate in reciprocal pixel side length between two ruler marks."""
    near_cm, near_px = near
    far_cm, far_px = far
    fraction = (1 / size_px - 1 / near_px) / (1 / far_px - 1 / near_px)
    return near_cm + fraction * (far_cm - near_cm)


def pixel_curve(rows, key, *, single_photo=False):
    groups = [row[key] for row in rows]
    if any(not isinstance(group, (tuple, list)) or (len(group) != 1 if single_photo else len(group) < 3) or
           not all(type(v) in (float, int) and math.isfinite(v) and v > 0 for v in group)
           for group in groups):
        count = "需要一张照片的一个有效读数" if single_photo else "至少需要三个有效像素读数"
        raise ValueError(f"每个位置的 {key} {count}")
    if any(min(near) <= max(far) for near, far in zip(groups, groups[1:])):
        raise ValueError(f"{key} 应从近到远明显变小，请核对卷尺位置和码文")
    return [(row["distance_cm"], median(group)) for row, group in zip(rows, groups)]


def fit_distances(rows, tolerance_cm=0.5, *, single_photo=False):
    """Check the interior ruler marks without using them to predict themselves."""
    distances = tuple(row["distance_cm"] for row in rows)
    anchor_distances = ANCHORS_BY_LAYOUT.get(distances)
    if anchor_distances is None or (distances == THREE_PHOTO_LAYOUT and not single_photo):
        raise ValueError(f"需要按 {DISTANCE_LABEL} cm 依次摆放并采样")
    if not math.isfinite(tolerance_cm) or tolerance_cm <= 0:
        raise ValueError("复核容差必须是正的厘米数")
    samples = pixel_curve(rows, "pixel_sizes", single_photo=single_photo)
    model = {"anchors": [(cm, px) for cm, px in samples if cm in anchor_distances], "checks": []}
    dimensions = any(key in row for row in rows for key in DIMENSION_FIELDS)
    if dimensions or single_photo:
        if ((distances not in FOUR_POINT_LAYOUTS and distances != THREE_PHOTO_LAYOUT)
                or any(key not in row for row in rows for key in DIMENSION_FIELDS)):
            raise ValueError("双轴标定需要各尺距完整的像素宽、高与逐帧读数")
        widths = pixel_curve(rows, "pixel_widths", single_photo=single_photo)
        heights = pixel_curve(rows, "pixel_heights", single_photo=single_photo)
        for row, (_, width), (_, height) in zip(rows, widths, heights):
            if (len(row["pixel_widths"]) != len(row["pixel_sizes"]) or
                    len(row["pixel_heights"]) != len(row["pixel_sizes"]) or
                    row["width_px"] != width or row["height_px"] != height):
                raise ValueError("宽高采样数量或中位数与逐帧记录不一致")
        model.update(width_anchors=widths, height_anchors=heights)
    for i, (cm, size_px) in enumerate(samples):
        if cm in anchor_distances:
            continue
        check = {"distance_cm": cm}
        if dimensions:
            w_estimate = interpolate_distance(widths[i][1], widths[0], widths[-1])
            h_estimate = interpolate_distance(heights[i][1], heights[0], heights[-1])
            estimate = (w_estimate + h_estimate) / 2
            check.update(from_width_cm=w_estimate, from_height_cm=h_estimate)
        else:
            estimate = distance_cm(model, size_px)
        error = estimate - cm
        if abs(error) > tolerance_cm + 1e-12:
            raise ValueError(f"{cm} cm 复核得到 {estimate:.2f} cm，误差 {error:+.2f} cm，超出 ±{tolerance_cm:g} cm")
        model["checks"].append({**check, "estimate_cm": estimate, "error_cm": error})
    return model


def distance_cm(model, size_px, *, curve="anchors", far_margin_cm=0.):
    anchors = model[curve]
    for near, far in zip(anchors, anchors[1:]):
        if far[1] <= size_px <= near[1]:
            return interpolate_distance(size_px, near, far)
    near_cm, max_px = anchors[0]
    far_cm, min_px = anchors[-1]
    if far_margin_cm > 0 and 0 < size_px < min_px:
        estimate = interpolate_distance(size_px, anchors[-2], anchors[-1])
        if estimate <= far_cm + far_margin_cm + 1e-8:
            return estimate
    axis = {"width_anchors": "码宽", "height_anchors": "码高"}.get(curve, "等效边长")
    limit = f"，远端允许外推至 {far_cm + far_margin_cm:g} cm" if far_margin_cm > 0 else ""
    raise ValueError(f"{axis} {size_px:.1f} px 超出标定范围 {min_px:.1f}–{max_px:.1f} px"
                     f"（尺距 {near_cm}–{far_cm} cm{limit}）")


def ruler_input(vision, prompt):
    """Keep receiving the Pi camera topic until the operator submits a terminal line."""
    print(prompt, end="", flush=True)
    vision.positioning = True
    try:
        while not select.select([sys.stdin], [], [], 0)[0]:
            vision.robot.wait(0.04)
        return input()
    finally:
        vision.positioning = False


def prompted_sample(vision, target, identity, prompt, *, preview=None, distance_cm=None):
    from rack_qr_scan import VisionTimeout

    message = "将二维码四角和周围白边摆进画面，停稳后在终端按回车"
    while True:
        question = f"{prompt} [回车/q] "
        if preview is None:
            answer = input(question)
        else:
            preview.stage(distance_cm, message)
            answer = ruler_input(vision, question)
        if answer.strip().lower() == "q":
            return None
        if preview is not None:
            preview.stage(distance_cm, "正在采集，请保持静止")
        try:
            sample = capture_stationary(vision, target)
            if identity and any(sample[k] != value for k, value in identity.items()):
                raise ValueError("码文、分辨率或相机坐标系变化，请恢复后重采")
            return sample
        except (VisionTimeout, ValueError) as exc:
            print(f"本次未采用：{exc}", flush=True)
            message = "本次采样未通过。请检查画面和终端提示，摆好后再按回车"


def save_sample(vision, directory, sample, **values):
    """Save the image paired with its corners, observed sizes and ruler position."""
    frame = sample.pop("_image")
    corners = vision.np.rint(sample["corners"]).astype("int32")
    vision.cv.polylines(frame, [corners], True, (0, 200, 0), 2)
    path = directory / f"capture_{time.time_ns()}.png"
    if not vision.cv.imwrite(str(path), frame):
        raise OSError(f"写入照片失败：{path}")
    row = {**sample, **values, "image": path.name}
    with (directory / "samples.jsonl").open("a", encoding="utf-8") as out:
        print(json.dumps(row, ensure_ascii=False, allow_nan=False), file=out)
    return row


def tag_side_m(vision_config, text):
    """The printed side excludes the quiet zone; an arbitrary paper tag uses the default."""
    from rack_qr_scan import Vision

    if Vision._matches("RACK", text):
        return vision_config["qr_side_overrides_m"].get(text.split("_")[0], vision_config["qr_side_m"])
    return vision_config["qr_side_m"]


def estimate_sample(model, sample, vision_config, *, far_margin_cm=0.):
    """Return the longitudinal gap in cm and whether any axis used extrapolation."""
    from rack_qr_scan import Vision

    text = sample["text"]
    if not (Vision._matches("RACK", text) or model["plain_text"] and text == model["text"]):
        raise ValueError("请使用货架作业码或本次标定的纸码")
    if any(sample[k] != model[k] for k in CAMERA_FIELDS):
        raise ValueError("分辨率或相机坐标系与标定时不同")
    if not math.isclose(tag_side_m(vision_config, text), model["qr_side_m"]):
        raise ValueError("二维码的配置边长与标定时不同")
    width, height, last_size = apparent_dimensions(sample)
    if "width_anchors" in model or "height_anchors" in model:
        if not ("width_anchors" in model and "height_anchors" in model):
            raise ValueError("测距模型缺少宽或高的标定点，请重新标定")
        if ("width_px" in sample) != ("height_px" in sample):
            raise ValueError("本次采样的宽高记录不完整")
        from_width = distance_cm(model, sample.get("width_px", width), curve="width_anchors",
                                 far_margin_cm=far_margin_cm)
        from_height = distance_cm(model, sample.get("height_px", height), curve="height_anchors",
                                  far_margin_cm=far_margin_cm)
        extrapolated = max(from_width, from_height) > model["width_anchors"][-1][0] + 1e-8
        return (from_width + from_height) / 2, extrapolated
    estimate = distance_cm(model, sample.get("size_px", last_size), far_margin_cm=far_margin_cm)
    return estimate, estimate > model["anchors"][-1][0] + 1e-8


def estimate_sample_cm(model, sample, vision_config, *, far_margin_cm=0.):
    return estimate_sample(model, sample, vision_config, far_margin_cm=far_margin_cm)[0]


def calibrate(vision, directory, target, plain_text, tolerance, *, preview=None):
    identity = None
    while True:
        rows = []
        for cm in DISTANCES_CM:
            sample = prompted_sample(vision, target, identity, f"车头距码面 {cm} cm",
                                     preview=preview, distance_cm=cm)
            if sample is None:
                return None
            identity = {k: sample[k] for k in ("text", *CAMERA_FIELDS)}
            target = sample["text"]
            rows.append(save_sample(vision, directory, sample, distance_cm=cm))
            print(f"{target}  宽 {sample['width_px']:.1f} px × 高 {sample['height_px']:.1f} px", flush=True)
        try:
            result = fit_distances(rows, tolerance)
        except ValueError as exc:
            print(f"复核失败：{exc}。请核对摆放，从 {DISTANCES_CM[0]} cm 重新采样。", flush=True)
            continue
        model = {**result, **identity, "plain_text": plain_text, "tolerance_cm": tolerance,
                 "qr_side_m": tag_side_m(vision.config, target),
                 "reference": "车头固定标记至二维码平面的纵向间距",
                 "points": [{k: row[k] for k in ("distance_cm", *DIMENSION_FIELDS, "size_px", "pixel_sizes", "image")}
                            for row in rows]}
        path = directory / "model.json"
        path.write_text(json.dumps(model, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        # Publish only an accepted, complete model. Keep the per-session copy with its samples.
        latest = directory.parent / "model.json"
        pending = directory / "accepted.tmp"
        pending.symlink_to(Path(directory.name) / path.name)
        pending.replace(latest)
        for check in result["checks"]:
            print(f"{check['distance_cm']} cm 复核得到 {check['estimate_cm']:.2f} cm", flush=True)
        print(f"已保存 {latest}", flush=True)
        return model


def load_model(path):
    from rack_qr_scan import Vision

    saved = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(saved, dict) or not all(k in saved for k in CAMERA_FIELDS) or type(saved.get("plain_text")) is not bool:
        raise ValueError("缺少可用的二维码标定记录，请选择此次生成的 model.json")
    source = saved.get("source")
    single_photo = source in ("four_photos", "three_photos")
    if single_photo:
        photo_marks = tuple(row["distance_cm"] for row in saved["points"])
        expected = FOUR_POINT_LAYOUTS if source == "four_photos" else (THREE_PHOTO_LAYOUT,)
        if photo_marks not in expected:
            raise ValueError("照片模型的采样尺距与标记的来源不一致")
    text = saved.get("text")
    unknown_photo = single_photo and text is None and not saved["plain_text"]
    if not unknown_photo and (not isinstance(text, str) or not text
                              or not saved["plain_text"] and not Vision._matches("RACK", text)):
        raise ValueError("缺少可用的二维码标定记录，请选择此次生成的 model.json")
    side = saved.get("qr_side_m", 0.04)  # Earlier files used the 4 cm printed target.
    if type(side) not in (int, float) or not math.isfinite(side) or side <= 0:
        raise ValueError("模型中的二维码边长无效，请重新标定")
    fitted = fit_distances(saved["points"], saved["tolerance_cm"], single_photo=single_photo)
    if ("width_anchors" in saved or "height_anchors" in saved) and "width_anchors" not in fitted:
        raise ValueError("双轴测距模型缺少原始宽高采样，请重新标定")
    return {**saved, "qr_side_m": side, **fitted}


def measure(vision, directory, model, once=False, *, preview=None):
    target = ("RACK", model["text"]) if model["plain_text"] else "RACK"
    while True:
        sample = (capture_stationary(vision, target) if once
                  else prompted_sample(vision, target, None, "试测：停稳后采样", preview=preview))
        if sample is None:
            return
        try:
            estimate, extrapolated = estimate_sample(model, sample, vision.config,
                                                     far_margin_cm=rack_far_margin_cm(model))
        except ValueError as exc:
            save_sample(vision, directory, sample, estimate_cm=None)
            if once:
                raise
            print(exc, flush=True)
            continue
        save_sample(vision, directory, sample, estimate_cm=estimate, extrapolated=extrapolated)
        label = "（外推估距）" if extrapolated else ""
        print(f"{sample['text']}  宽 {sample['width_px']:.1f} px × 高 {sample['height_px']:.1f} px，"
              f"车头至码面 {estimate:.2f} cm{label}", flush=True)
        if once:
            return


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for mode in ("calibrate", "measure"):
        cmd = commands.add_parser(mode, help=f"采集 {DISTANCE_LABEL} cm 并复核" if mode == "calibrate" else "加载实测模型测距")
        cmd.add_argument("--config", type=Path, help="可选，读取 field.json 中的相机话题和识别设置")
        cmd.add_argument("--output", type=Path, default=DEFAULT_MODEL.parent, help="记录目录的上级目录")
        if mode == "calibrate":
            cmd.add_argument("--web", action="store_true", help="在浏览器预览完整相机画面，终端回车采样")
            cmd.add_argument("--text", help="自制纸码的完整内容；默认自动识别任一货架码")
            cmd.add_argument("--tolerance-cm", type=float, default=0.5, help="每个复核点的允许误差，默认 0.5 cm")
        else:
            cmd.add_argument("--model", type=Path, help="默认读取记录目录下最近通过复核的 model.json")
            cmd.add_argument("--once", action="store_true", help="停稳后直接测一次并退出")
    args = parser.parse_args(argv)
    model = None
    if args.mode == "measure":
        path = args.model or args.output / DEFAULT_MODEL.name
        if not path.is_file():
            parser.error(f"未找到 {path}，请先 calibrate 或用 --model 指定已标定的文件")
        model = load_model(path)
    if model is None and (args.text == "" or not math.isfinite(args.tolerance_cm) or args.tolerance_cm <= 0):
        parser.error("纸码内容须非空，容差须为正数")
    plain_text = model["plain_text"] if model else args.text is not None
    config = args.config or (Path("field.json") if Path("field.json").is_file() else None)
    vision_cfg = json.loads(config.read_text(encoding="utf-8"))["vision"] if config else {}
    args.output.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix=args.mode+"_", dir=args.output)).resolve()
    print(f"本次实测目录：{directory}", flush=True)
    web = nullcontext()
    if args.mode == "calibrate" and args.web:
        from qr_range_preview import RangePreview
        web = RangePreview()
    with web as preview, range_camera(vision_cfg, directory, plain_text=plain_text, preview=preview) as vision:
        if model is None:
            model = calibrate(vision, directory, args.text or "RACK", plain_text, args.tolerance_cm,
                              preview=preview)
            if model is None:
                return 1
        measure(vision, directory, model, once=args.mode == "measure" and args.once, preview=preview)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyboardInterrupt, EOFError):
        raise SystemExit(130) from None
    except (ImportError, OSError, KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise SystemExit(str(exc)) from None

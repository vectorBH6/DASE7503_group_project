#!/usr/bin/env python3
"""以车头固定标记为零点，手动标定二维码像素大小与 3–13 cm 间距的关系。"""

import argparse
from contextlib import contextmanager
import json
import math
from pathlib import Path
from statistics import median
import tempfile
import time


@contextmanager
def range_camera(vision_config, run_dir, *, plain_text=False):
    """Open one passive ROS image subscriber for the whole measuring session."""
    import rclpy
    from rack_mission import CameraWait
    from rack_qr_scan import Vision

    vision_type = Vision
    if plain_text:
        try:
            import zxingcpp
        except ImportError:
            zxingcpp = None

        class PaperVision(Vision):
            def observe(self, expected, timeout=8., metric=False):
                self.target = expected
                # Vision uses its target argument in diagnostic filenames. Keep
                # arbitrary QR payloads (including URLs) out of filesystem paths.
                return super().observe("paper_target", timeout=timeout, metric=False)

            def _matches(self, expected, text):
                if expected == "paper_target":
                    if isinstance(self.target, tuple):
                        rack, paper = self.target
                        return text == paper or super()._matches(rack, text)
                    return text == self.target
                return text == expected

            def _labels(self, gray):
                if zxingcpp is None:
                    return super()._labels(gray)
                labels = []
                for result in zxingcpp.read_barcodes(gray, formats=zxingcpp.BarcodeFormat.QRCode):
                    p = result.position
                    corners = [(v.x, v.y) for v in (p.top_left, p.top_right, p.bottom_right, p.bottom_left)]
                    labels.append((result.text, corners))
                return labels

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


def apparent_side(sample):
    """Effective side in pixels, sqrt(projected area), for a front-facing square."""
    corners = sample["corners"]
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
    return math.sqrt(abs(twice_area) / 2)


def capture_stationary(vision, target, timeout_s=10.0):
    """Capture three independent stopped-view observations taken after this call."""
    if not math.isfinite(timeout_s) or timeout_s <= 0:
        raise ValueError("采样等待时间须为正数")
    deadline = time.monotonic() + timeout_s
    sizes, observations = [], []
    signature = None
    for _ in range(3):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise ValueError("采样超时，请保持车和码静止后重采")
        s = vision.observe(target, timeout=remaining, metric=False)
        current = (s["text"], s["width"], s["height"], s["frame_id"])
        if signature is not None and current != signature:
            raise ValueError("采样中码文、分辨率或相机坐标系变化，请重采")
        signature = current
        target = s["text"]
        sizes.append(apparent_side(s))
        observations.append({"stamp": s["stamp"], "corners": s["corners"], "size_px": sizes[-1]})
    midpoint = median(sizes)
    if max(sizes) - min(sizes) > max(2., 0.03*midpoint):
        raise ValueError("连续观测的码大小发生变化，请停稳、等对焦稳定后重采")
    return {"text": s["text"], "width": s["width"], "height": s["height"],
            "frame_id": s["frame_id"], "stamp": s["stamp"], "observations": observations,
            "corners": s["corners"], "pixel_sizes": sizes, "size_px": midpoint,
            "_image": s["_image"]}


DISTANCES_CM = (3, 8, 13)
CAMERA_FIELDS = ("width", "height", "frame_id")
DEFAULT_MODEL = Path("qr_distance_runs/model.json")


def fit_distances(rows, tolerance_cm=0.5):
    """Fit the two endpoints. The 8 cm sample is used only to test the result."""
    if [r["distance_cm"] for r in rows] != list(DISTANCES_CM):
        raise ValueError("需要按 3、8、13 cm 放置并采集三组数据")
    if not math.isfinite(tolerance_cm) or tolerance_cm <= 0:
        raise ValueError("复核容差必须是正的厘米数")
    groups = [row["pixel_sizes"] for row in rows]
    if any(len(group) < 3 or not all(math.isfinite(v) and v > 0 for v in group)
           for group in groups):
        raise ValueError("每个位置至少需要三个有效像素尺寸")
    if any(min(near) <= max(far) for near, far in zip(groups, groups[1:])):
        raise ValueError("三处的码应从近到远明显变小，请核对卷尺位置和是否采了同一个码")
    near, middle, far = map(median, groups)
    scale = (13 - 3) / (1/far - 1/near)
    offset = 3 - scale/near
    predicted = scale/middle + offset
    error = predicted - 8
    if abs(error) > tolerance_cm:
        raise ValueError(f"8 cm 复核得到 {predicted:.2f} cm，误差 {error:+.2f} cm，超出 ±{tolerance_cm:g} cm")
    return {"scale_cm_px": scale, "offset_cm": offset, "min_px": far, "max_px": near,
            "holdout_estimate_cm": predicted, "holdout_error_cm": error}


def distance_cm(model, size_px):
    if not math.isfinite(size_px) or not model["min_px"] <= size_px <= model["max_px"]:
        raise ValueError(f"观测 {size_px:.1f} px 超出本次像素范围 "
                         f"{model['min_px']:.1f}–{model['max_px']:.1f} px，无法给出 3–13 cm 内的估计")
    return model["scale_cm_px"]/size_px + model["offset_cm"]


def prompted_sample(vision, target, identity, prompt):
    from rack_qr_scan import VisionTimeout

    while True:
        if input(f"{prompt} [回车/q] ").strip().lower() == "q":
            return None
        try:
            sample = capture_stationary(vision, target)
            if identity and any(sample[k] != value for k, value in identity.items()):
                raise ValueError("码文、分辨率或相机坐标系变化，请恢复后重采")
            return sample
        except (VisionTimeout, ValueError) as exc:
            print(f"本次未采用：{exc}", flush=True)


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


def estimate_sample_cm(model, sample, vision_config):
    """Return the measured longitudinal gap. Reject incompatible or out-of-range images."""
    from rack_qr_scan import Vision

    text = sample["text"]
    if not (Vision._matches("RACK", text) or model["plain_text"] and text == model["text"]):
        raise ValueError("请使用货架作业码或本次标定的纸码")
    if any(sample[k] != model[k] for k in CAMERA_FIELDS):
        raise ValueError("分辨率或相机坐标系与标定时不同")
    if not math.isclose(tag_side_m(vision_config, text), model["qr_side_m"]):
        raise ValueError("二维码的配置边长与标定时不同")
    last_size = apparent_side(sample)
    return distance_cm(model, sample.get("size_px", last_size))


def calibrate(vision, directory, target, plain_text, tolerance):
    identity = None
    while True:
        rows = []
        for cm in DISTANCES_CM:
            sample = prompted_sample(vision, target, identity, f"车头距码面 {cm} cm")
            if sample is None:
                return None
            identity = {k: sample[k] for k in ("text", *CAMERA_FIELDS)}
            target = sample["text"]
            rows.append(save_sample(vision, directory, sample, distance_cm=cm))
            print(f"{target}  {sample['size_px']:.1f} px", flush=True)
        try:
            result = fit_distances(rows, tolerance)
        except ValueError as exc:
            print(f"复核失败：{exc}。请核对摆放，从 3 cm 重新采样。", flush=True)
            continue
        model = {**result, **identity, "plain_text": plain_text, "tolerance_cm": tolerance,
                 "qr_side_m": tag_side_m(vision.config, target),
                 "reference": "车头固定标记至二维码平面的纵向间距",
                 "points": [{k: row[k] for k in ("distance_cm", "size_px", "pixel_sizes", "image")}
                            for row in rows]}
        path = directory / "model.json"
        path.write_text(json.dumps(model, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        # Publish only an accepted, complete model. Keep the per-session copy with its samples.
        latest = directory.parent / "model.json"
        pending = directory / "accepted.tmp"
        pending.symlink_to(Path(directory.name) / path.name)
        pending.replace(latest)
        print(f"8 cm 复核 {result['holdout_estimate_cm']:.2f} cm；已保存 {latest}", flush=True)
        return model


def load_model(path):
    from rack_qr_scan import Vision

    saved = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(saved, dict) or not all(k in saved for k in CAMERA_FIELDS)
            or not isinstance(saved.get("text"), str) or not saved["text"]
            or type(saved.get("plain_text")) is not bool
            or (not saved["plain_text"] and not Vision._matches("RACK", saved["text"]))):
        raise ValueError("缺少可用的二维码标定记录，请选择此次生成的 model.json")
    side = saved.get("qr_side_m", 0.04)  # Earlier files used the 4 cm printed target.
    if type(side) not in (int, float) or not math.isfinite(side) or side <= 0:
        raise ValueError("模型中的二维码边长无效，请重新标定")
    return {**saved, "qr_side_m": side, **fit_distances(saved["points"], saved["tolerance_cm"])}


def measure(vision, directory, model, once=False):
    target = ("RACK", model["text"]) if model["plain_text"] else "RACK"
    while True:
        sample = (capture_stationary(vision, target) if once
                  else prompted_sample(vision, target, None, "试测：停稳后采样"))
        if sample is None:
            return
        try:
            estimate = estimate_sample_cm(model, sample, vision.config)
        except ValueError as exc:
            save_sample(vision, directory, sample, estimate_cm=None)
            if once:
                raise
            print(exc, flush=True)
            continue
        save_sample(vision, directory, sample, estimate_cm=estimate)
        print(f"{sample['text']}  车头至码面 {estimate:.2f} cm", flush=True)
        if once:
            return


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for mode in ("calibrate", "measure"):
        cmd = commands.add_parser(mode, help="采集 3、8、13 cm 并复核" if mode == "calibrate" else "加载实测模型测距")
        cmd.add_argument("--config", type=Path, help="可选，读取 field.json 中的相机话题和识别设置")
        cmd.add_argument("--output", type=Path, default=DEFAULT_MODEL.parent, help="记录目录的上级目录")
        if mode == "calibrate":
            cmd.add_argument("--text", help="自制纸码的完整内容；默认自动识别任一货架码")
            cmd.add_argument("--tolerance-cm", type=float, default=0.5, help="8 cm 复核的允许误差，默认 0.5 cm")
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
    with range_camera(vision_cfg, directory, plain_text=plain_text) as vision:
        if model is None:
            model = calibrate(vision, directory, args.text or "RACK", plain_text, args.tolerance_cm)
            if model is None:
                return 1
        measure(vision, directory, model, once=args.mode == "measure" and args.once)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyboardInterrupt, EOFError):
        raise SystemExit(130) from None
    except (ImportError, OSError, KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise SystemExit(str(exc)) from None

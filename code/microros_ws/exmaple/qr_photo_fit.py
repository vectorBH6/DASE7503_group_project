#!/usr/bin/env python3
"""用四张原始尺距照片的二维码宽高建立测距表。"""
import argparse
import json
import math
from pathlib import Path
import tempfile

import cv2
import numpy as np

from qr_distance import DISTANCES_CM, FOUR_POINT_LAYOUTS, apparent_dimensions, fit_distances, tag_side_m
from rack_qr_scan import DEFAULT_VISION, Vision, decode_finders


def read_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def write_json(path, data):
    payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        pending = Path(stream.name)
    try:
        pending.write_text(payload, encoding="utf-8")
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def photo_manifest(directory):
    path = directory / "manifest.json"
    if not path.exists():
        layouts = [layout for layout in FOUR_POINT_LAYOUTS
                   if all((directory / f"{cm}cm.png").is_file() for cm in layout)]
        if len(layouts) > 1:
            raise ValueError("目录里有两套完整尺距照片，请将每组放在各自的目录")
        return (layouts[0] if layouts else DISTANCES_CM), {}
    entries = read_json(path)["photos"]
    if not isinstance(entries, list) or len(entries) != len(DISTANCES_CM):
        raise ValueError("manifest.json 的 photos 应分别列出四个尺距的照片")
    photos = {p["image"]: p for p in entries}
    distances = tuple(sorted(p["distance_cm"] for p in entries))
    if distances not in FOUR_POINT_LAYOUTS:
        raise ValueError("manifest.json 中的四个尺距不属于已知标定布局")
    for cm in distances:
        name = f"{cm}cm.png"
        if (name not in photos or photos[name]["distance_cm"] != cm
                or not isinstance(photos[name]["frame_id"], str)):
            raise ValueError(f"manifest.json 中 {name} 的尺距或相机坐标系有误")
    if len({p["frame_id"] for p in entries}) != 1:
        raise ValueError("四张照片的相机坐标系不一致")
    return distances, photos


def decoded_corners(gray):
    try:
        import zxingcpp
    except ImportError:
        zxingcpp = None
    detector = cv2.QRCodeDetector()
    for scale in (1, 2):
        view = gray if scale == 1 else cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        if scale == 2:
            view = cv2.addWeighted(view, 2.5, cv2.GaussianBlur(view, (0, 0), 2), -1.5, 0)
        labels = []
        if zxingcpp is not None:
            for label in zxingcpp.read_barcodes(view, formats=zxingcpp.BarcodeFormat.QRCode):
                p = label.position
                labels.append((label.text, [(v.x, v.y) for v in (p.top_left, p.top_right, p.bottom_right, p.bottom_left)]))
        if not labels:
            ok, texts, points, _ = detector.detectAndDecodeMulti(view)
            if ok:
                labels = [(text, corners) for text, corners in zip(texts, points) if text]
        if not labels:
            text, points, _ = detector.detectAndDecode(view)
            if text:
                labels = [(text, points)]
        if not labels:
            labels = decode_finders(view, cv2, np, detector)
        if labels:
            if len(labels) != 1 or not Vision._matches("RACK", labels[0][0]):
                raise ValueError("请使用同一张货架码，或手工标注对应码的四角")
            text, points = labels[0]
            corners = (np.asarray(points).reshape(4, 2) + 0.5)/scale - 0.5
            return text, corners.tolist()
    raise ValueError("未读出二维码，请提供这张原图上黑色码区的四角（--corners）")


def fit_photos(directory, *, corners=None, text=None, config=None, publish=None):
    distances, manifest = photo_manifest(directory)
    filenames = [f"{cm}cm.png" for cm in distances]
    manual = read_json(corners) if corners else {}
    if not isinstance(manual, dict) or set(manual) - set(filenames):
        raise ValueError(f"四角文件应使用 {'、'.join(filenames)} 作为键")
    if text is not None and not Vision._matches("RACK", text):
        raise ValueError("--text 应填写货架码的完整原文，例如 RACKA_JH32")
    vision = dict(DEFAULT_VISION)
    if config:
        vision.update(read_json(config)["vision"])
    rows, decoded = [], set()
    image_size = None
    for cm, name in zip(distances, filenames):
        path = directory / name
        if not path.is_file():
            raise ValueError(f"缺少 {path}")
        gray = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if gray is None:
            raise ValueError(f"无法打开 {path}")
        height, width = gray.shape
        if manifest and (width, height) != (manifest[name]["width"], manifest[name]["height"]):
            raise ValueError(f"{name} 的图像分辨率与 manifest.json 不一致，请使用相机保存的原始图像")
        if image_size is not None and image_size != (width, height):
            raise ValueError(f"{name} 和其它照片的分辨率不一致")
        image_size = width, height
        try:
            if name in manual:
                points = np.asarray(manual[name], dtype=float)
                if points.shape != (4, 2):
                    raise ValueError("需要左上、右上、右下、左下四个黑码外角的原图坐标")
                points = points.tolist()
                observed = None
            else:
                observed, points = decoded_corners(gray)
                decoded.add(observed)
                if len(decoded) > 1 or text is not None and text != observed:
                    raise ValueError(f"码文不一致，当前读到 {observed}")
            w, h, side = apparent_dimensions(dict(width=width, height=height, corners=points))
        except (TypeError, ValueError, cv2.error) as exc:
            raise ValueError(f"{name}：{exc}") from exc
        rows.append(dict(distance_cm=cm, image=name, corners=points, decoded_text=observed,
                         corner_source="manual" if name in manual else "decoded",
                         width_px=w, height_px=h, size_px=side, pixel_widths=[w], pixel_heights=[h], pixel_sizes=[side]))
        print(f"{cm} cm  宽 {w:.2f} px × 高 {h:.2f} px")
    target = next(iter(decoded), text)
    frame_id = manifest[filenames[0]]["frame_id"] if manifest else None
    side_m = tag_side_m(vision, target) if target else vision["qr_side_m"]
    if type(side_m) not in (float, int) or not math.isfinite(side_m) or side_m <= 0:
        raise ValueError("配置中的黑色码区边长无效")
    result = dict(source="four_photos", text=target, plain_text=False,
                  text_source="decoded" if decoded else "declared" if text else "unknown",
                  qr_side_m=side_m, width=width, height=height, frame_id=frame_id, points=rows,
                  reference="车头固定标记至二维码平面的纵向间距", tolerance_cm=0.5)
    write_json(directory / "measurements.json", result)
    fit = fit_distances(rows, 0.5, single_photo=True)
    result.update(fit)
    for check in fit["checks"]:
        print(f"{check['distance_cm']} cm 复核得到 {check['estimate_cm']:.2f} cm")
    write_json(directory / "model.json", result)
    print(f"已保存 {directory/'model.json'}")
    if publish:
        if not manifest or target is None:
            raise ValueError("实车发布需要拍摄产生的 manifest.json 和真实货架码文；全部手工标注时请用 --text 指定原文")
        write_json(publish, result)
        print(f"已更新实车测距模型 {publish}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="四张原始尺距 PNG 照片所在的目录")
    parser.add_argument("--corners", type=Path, help="手工黑码外角 JSON，键为文件名，顺序为左上、右上、右下、左下")
    parser.add_argument("--text", help="手工标定时已确认的货架码文")
    parser.add_argument("--config", type=Path, help="拍摄小车的 field.json，用于打印码物理边长配置")
    parser.add_argument("--publish", type=Path, help="通过复核后发布到指定的实车模型路径")
    args = parser.parse_args()
    try:
        fit_photos(args.directory, corners=args.corners, text=args.text, config=args.config, publish=args.publish)
    except (OSError, KeyError, TypeError, ValueError, cv2.error) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()

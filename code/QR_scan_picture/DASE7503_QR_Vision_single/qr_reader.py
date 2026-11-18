"""比赛二维码的解码与图片回放。坐标始终对应原始图像。"""
import argparse
from dataclasses import dataclass
from pathlib import Path
import re

import cv2
import zxingcpp


COURSE_CODE = re.compile(rb'START|END|RACK[A-D]_[A-Za-z0-9]{4}')
TARGETS = ('START', 'RACKA', 'RACKB', 'RACKC', 'RACKD', 'END')


@dataclass(frozen=True)
class Detection:
    text: str
    corners: tuple

    @property
    def center(self):
        return [sum(axis) / 4 for axis in zip(*self.corners)]


def read_labels(gray):
    results = zxingcpp.read_barcodes(gray, formats=zxingcpp.BarcodeFormat.QRCode)
    labels = []
    for result in results:
        if not COURSE_CODE.fullmatch(result.bytes):
            continue
        pos = result.position
        corners = tuple((p.x, p.y) for p in
                        (pos.top_left, pos.top_right, pos.bottom_right, pos.bottom_left))
        labels.append(Detection(result.bytes.decode('ascii'), corners))
    return labels, bool(results)


class QrReader:
    def __init__(self):
        self.contrast = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(12, 12))

    def read(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        labels, saw_code = read_labels(gray)
        if not labels:
            # 对逆光、黑色支架附近的标签再做一次局部对比度增强。
            labels, saw_enhanced = read_labels(self.contrast.apply(gray))
            saw_code = saw_code or saw_enhanced
        if len(labels) == 1:
            return labels[0], '已解码'
        if labels:
            return None, '画面内有多个作业码，请只对准一个'
        if saw_code:
            return None, '已读到二维码，内容不符合作业格式'
        return None, '画面中没有可解码的二维码'


def check_results(directory):
    """只统计成对的原文和截图。同一货架出现不同后缀时提示人工核对。"""
    if not directory.is_dir():
        raise SystemExit(f'找不到结果目录 {directory}')
    evidence = {target: {} for target in TARGETS}
    for path in sorted(directory.glob('*.txt')):
        raw = path.read_bytes().rstrip(b'\r\n')
        screenshot = path.with_suffix('.png')
        if COURSE_CODE.fullmatch(raw) and screenshot.is_file() and screenshot.stat().st_size:
            text = raw.decode('ascii')
            evidence[text.split('_')[0]][text] = screenshot
    ready = 0
    for target, entries in evidence.items():
        if not entries:
            print(f'{target} 缺少原文或截图')
        elif len(entries) > 1:
            print(f'{target} 有不同码文，请核对本组后缀 {", ".join(entries)}')
        else:
            text, screenshot = next(iter(entries.items()))
            print(f'{text}  {screenshot}')
            ready += 1
    print(f'已配对 {ready}/6')
    return ready == len(TARGETS)


def main():
    parser = argparse.ArgumentParser(description='回放一张相机照片，或核对六类扫码证据')
    parser.add_argument('path', type=Path)
    parser.add_argument('--results', action='store_true', help='核对指定结果目录')
    args = parser.parse_args()
    if args.results:
        return 0 if check_results(args.path) else 1
    path = args.path
    image = cv2.imread(str(path))
    if image is None:
        parser.exit(2, f'无法读取照片 {path}\n')
    label, reason = QrReader().read(image)
    if label is None:
        parser.exit(1, reason + '\n')
    print(f'{label.text}  中心像素 {label.center}  四角 {label.corners}')


if __name__ == '__main__':
    raise SystemExit(main())

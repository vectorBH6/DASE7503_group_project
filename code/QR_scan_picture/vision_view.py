#!/usr/bin/env python3
"""ROS 2 camera preview and Q-to-scan interface, served on localhost."""
import argparse
import json
import math
import os
import secrets
import signal
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import cv2
from cv_bridge import CvBridge
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from rclpy.utilities import remove_ros_args
from sensor_msgs.msg import Image
from std_msgs.msg import Empty, String


IMAGE_TOPIC = '/camera/image_raw'
PREVIEW_WIDTH = 800


PAGE = r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>二维码视觉界面</title><style>
*{box-sizing:border-box}body{margin:0;background:#101721;color:#ebf2f8;font:16px system-ui,sans-serif}
main{max-width:1100px;margin:auto;padding:20px}h1{font-size:22px;margin:0 0 8px}
.hint{color:#b5c7d8;margin:0 0 16px}.view{position:relative;background:#070a0f;aspect-ratio:16/9;display:flex;align-items:center;justify-content:center;border-radius:10px;overflow:hidden}
.view img{width:100%;height:100%;object-fit:contain}.overlay{position:absolute;background:#202a37e8;padding:10px 16px;border-radius:6px;text-align:center}
.info{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:15px}.card{background:#1c2938;border-radius:8px;padding:12px;overflow-wrap:anywhere}.label{color:#a9bdcf;font-size:14px;margin-bottom:5px}.value{font-size:18px}.wide{grid-column:1/-1}.notice{min-height:1.5em;color:#ffd88a;margin-top:12px}
@media(max-width:650px){.info{grid-template-columns:1fr}.wide{grid-column:auto}}
</style></head><body><main>
<h1 id="heading">二维码视觉界面</h1><p class="hint" id="hint">点击页面后按 Q，开始一次扫码。请先让小车停稳。</p>
<div class="view"><img id="video" alt=""><div class="overlay" id="overlay">等待相机画面</div></div>
<div class="info">
<div class="card"><div class="label">相机状态</div><div id="camera" class="value">等待画面</div></div>
<div class="card"><div class="label">扫码状态</div><div id="status" class="value">等待扫码</div></div>
<div class="card"><div class="label">识别结果</div><div id="result" class="value">—</div></div>
<div class="card"><div class="label">水平偏移（二维码中心相对画面中心）</div><div id="offset" class="value">—</div></div>
<div class="card wide"><div class="label">截图路径（树莓派）</div><div id="path">—</div></div>
</div><div id="notice" class="notice"></div></main><script>
const token = '__TOKEN__';
const byId = id => document.getElementById(id);
const teleop = new URLSearchParams(location.search).has('teleop');
if (teleop) {
  document.title = byId('heading').textContent = 'Lift Scan 相机预览';
  byId('hint').textContent = '切回遥控终端驾驶，停车后按 N 扫码。';
}
let previousUrl = null, busy = false;
async function updateImage(){
  try {
    const r = await fetch('/frame', {cache:'no-store'});
    if (r.ok) {
      const blob = await r.blob();
      const url = URL.createObjectURL(blob), old = previousUrl;
      previousUrl = url;
      byId('video').onload = () => { if(old) URL.revokeObjectURL(old); };
      byId('video').src = url;
    }
  } catch (_) {}
  setTimeout(updateImage, 200);
}
async function updateStatus(){
  try {
    const r = await fetch('/status', {cache:'no-store'}), s = await r.json();
    byId('camera').textContent = s.camera;
    byId('status').textContent = s.status;
    byId('result').textContent = s.result || '—';
    byId('offset').textContent = s.offset === null ? '—' :
      (s.offset > 0 ? '向右 ' : s.offset < 0 ? '向左 ' : '居中 ') + Math.abs(s.offset).toFixed(1) + ' px';
    byId('path').textContent = s.path || '—';
    byId('overlay').textContent = s.camera;
    byId('overlay').hidden = s.camera_ok;
    if (teleop) byId('video').style.visibility = s.camera_ok ? 'visible' : 'hidden';
  } catch (_) {
    byId('camera').textContent = '界面服务连接中断';
    byId('overlay').textContent = '界面服务连接中断';
    byId('overlay').hidden = false;
    if (teleop) byId('video').style.visibility = 'hidden';
  }
  setTimeout(updateStatus, 500);
}
if (!teleop) document.addEventListener('keydown', async e => {
  if (e.key.toLowerCase() !== 'q' || e.repeat || e.ctrlKey || e.altKey || e.metaKey || busy) return;
  e.preventDefault(); busy = true;
  try {
    const r = await fetch('/scan', {method:'POST',headers:{'X-Vision-Token':token}});
    const data = await r.json();
    byId('notice').textContent = r.status === 403 ? '界面服务可能已重启，请刷新页面后再按 Q。' : data.message;
  } catch (_) { byId('notice').textContent = '无法连接界面服务，请检查树莓派终端和 SSH 连接。'; }
  finally { busy = false; }
});
updateImage(); updateStatus();
</script></body></html>'''


class VisionView(Node):
    def __init__(self, lift_scan=False):
        super().__init__('vision_view')
        self.lift_scan = lift_scan
        self.frame_timeout = 1.0 if lift_scan else 3.0
        self.camera_process = None
        self.lock = threading.Lock()
        self.bridge = CvBridge()
        self.jpeg = None
        self.frame_time = 0.0
        self.last_encode = 0.0
        self.scan_state = '等待扫码'
        self.result = ''
        self.path = ''
        self.offset = None
        self.pending_at = 0.0
        self.scan_publisher = self.create_publisher(Empty, '/vision/scan', 10)
        self.offset_publisher = self.create_publisher(String, '/vision/qr_offset', 10)
        image_qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.create_subscription(Image, IMAGE_TOPIC, self.on_image, image_qos)
        self.create_subscription(String, '/vision/status', self.on_status, 10)
        self.create_subscription(String, '/vision/qr_text', self.on_text, 10)
        if lift_scan:
            # Let DDS discover a camera that is already running before starting one.
            self.camera_timer = self.create_timer(2.0, self.check_camera)

    def check_camera(self):
        if self.camera_process is not None:
            code = self.camera_process.poll()
            if code is None:
                return
            self.get_logger().warning(f'相机启动程序已退出（{code}），可手动运行 bash vision.sh camera')
            self.camera_timer.cancel()
            self.stop_camera()
        elif self.count_publishers(IMAGE_TOPIC):
            self.camera_timer.cancel()
        else:
            try:
                self.camera_process = subprocess.Popen(
                    ['bash', str(Path(__file__).with_name('vision.sh')), 'camera'],
                    stdin=subprocess.DEVNULL, start_new_session=True)
            except OSError as exc:
                self.camera_timer.cancel()
                self.get_logger().warning(f'启动相机失败：{exc}')

    def stop_camera(self):
        process = self.camera_process
        if process is None:
            return
        try:
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                pass
            # ros2 run can exit before its camera_node child.
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
        self.camera_process = None

    def on_image(self, msg):
        now = time.monotonic()
        if now - self.last_encode < (0.1 if self.lift_scan else 0.15):
            return
        self.last_encode = now
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            height, width = frame.shape[:2]
            if self.lift_scan and width > PREVIEW_WIDTH:
                size = (PREVIEW_WIDTH, max(1, round(height * PREVIEW_WIDTH / width)))
                frame = cv2.resize(frame, size, interpolation=cv2.INTER_AREA)
            ok, jpeg = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
            if ok:
                with self.lock:
                    self.jpeg = jpeg.tobytes()
                    self.frame_time = time.monotonic()
        except Exception as exc:
            self.get_logger().warning(f'画面转换失败: {exc}')

    def on_status(self, msg):
        try:
            event = json.loads(msg.data)
            if not isinstance(event, dict):
                return
            state = event.get('state')
            if state not in ('SCANNING', 'SUCCEEDED', 'TIMEOUT', 'ERROR'):
                return
            offset_event = {'state': state, 'valid': False}
            offset = None
            if state == 'SUCCEEDED':
                center = event.get('center_px')
                width = event.get('width')
                if (isinstance(center, (list, tuple)) and len(center) == 2
                        and isinstance(center[0], (int, float)) and not isinstance(center[0], bool)
                        and isinstance(width, (int, float)) and not isinstance(width, bool)
                        and math.isfinite(center[0]) and math.isfinite(width) and width > 0):
                    offset = float(center[0]) - float(width) / 2.0
                    offset_event.update(valid=True, text=event.get('text', ''),
                                        offset_x_px=offset, offset_x_normalized=offset / (width / 2.0),
                                        center_px=center, width=width, height=event.get('height'),
                                        frame_id=event.get('frame_id', ''),
                                        stamp_sec=event.get('stamp_sec'),
                                        stamp_nanosec=event.get('stamp_nanosec'))
                else:
                    offset_event['reason'] = '成功状态中缺少有效的图像宽度或二维码中心'
            elif event.get('reason'):
                offset_event['reason'] = event['reason']
            with self.lock:
                self.pending_at = 0.0
                self.offset = offset
                if state == 'SCANNING':
                    self.scan_state = '正在识别'
                    self.result = self.path = ''
                elif state == 'SUCCEEDED':
                    self.scan_state = '识别成功'
                    self.result = str(event.get('text', ''))
                    self.path = str(event.get('screenshot', ''))
                elif state == 'TIMEOUT':
                    self.scan_state = '识别超时：' + str(event.get('reason', ''))
                elif state == 'ERROR':
                    self.scan_state = '识别出错：' + str(event.get('reason', ''))
            self.offset_publisher.publish(String(data=json.dumps(offset_event, ensure_ascii=False)))
        except (ValueError, TypeError):
            self.get_logger().warning('收到无法解析的扫码状态')

    def on_text(self, msg):
        with self.lock:
            self.result = msg.data

    def trigger(self):
        if self.scan_publisher.get_subscription_count() == 0:
            return False, '没有找到扫码节点，请先运行 bash vision.sh scan。'
        with self.lock:
            if self.scan_state == '正在识别' or self.pending_at:
                return False, '本次扫码还在进行，请等待结果。'
            self.result = self.path = ''
            self.offset = None
            self.scan_state = '已发送指令，等待扫码节点响应'
            self.pending_at = time.monotonic()
        self.scan_publisher.publish(Empty())
        return True, '已发送扫码指令。'

    def snapshot(self):
        with self.lock:
            age = time.monotonic() - self.frame_time if self.frame_time else None
            camera_ok = age is not None and age < self.frame_timeout
            camera = '正在接收画面' if camera_ok else ('画面已中断' if age is not None else '等待相机画面')
            if self.pending_at and time.monotonic() - self.pending_at > 15:
                self.pending_at = 0.0
                self.scan_state = '未收到扫码状态，请检查扫码节点'
            return {'camera': camera, 'camera_ok': camera_ok, 'status': self.scan_state,
                    'result': self.result, 'path': self.path, 'offset': self.offset}

    def frame(self):
        with self.lock:
            if time.monotonic() - self.frame_time < self.frame_timeout:
                return self.jpeg
            return None


def make_handler(node, token):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send_data(self, code, body, content_type):
            self.send_response(code)
            self.send_header('Content-Type', content_type)
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def send_json(self, code, data):
            self.send_data(code, json.dumps(data, ensure_ascii=False).encode(), 'application/json; charset=utf-8')

        def do_GET(self):
            route = self.path.split('?', 1)[0]
            if route == '/':
                self.send_data(200, PAGE.replace('__TOKEN__', token).encode(), 'text/html; charset=utf-8')
            elif route == '/frame':
                frame = node.frame()
                self.send_data(200 if frame else 503, frame or b'', 'image/jpeg')
            elif route == '/status':
                self.send_json(200, node.snapshot())
            else:
                self.send_data(404, b'', 'text/plain')

        def do_POST(self):
            if self.path != '/scan' or not secrets.compare_digest(self.headers.get('X-Vision-Token', ''), token):
                self.send_json(403, {'message': '请求无效'})
                return
            ok, message = node.trigger()
            self.send_json(200 if ok else 409, {'message': message})
    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lift-scan', action='store_true', help='使用遥控预览尺寸，并按需启动相机')
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = VisionView(lift_scan=args.lift_scan)
    try:
        server = ThreadingHTTPServer(('127.0.0.1', 8765), make_handler(node, secrets.token_urlsafe(24)))
    except OSError as exc:
        node.destroy_node()
        rclpy.try_shutdown()
        raise SystemExit(f'无法启动界面服务：{exc}')
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    if args.lift_scan:
        print('Lift Scan 相机预览已启动，等待画面。', flush=True)
    else:
        print('界面已启动：请在电脑建立 SSH 端口转发后打开 http://127.0.0.1:8765', flush=True)
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.stop_camera()
        server.shutdown()
        server.server_close()
        thread.join()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

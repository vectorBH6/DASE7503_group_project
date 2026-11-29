"""Read-only HTTP display for the Pi's stationary QR calibration camera."""
import base64
import errno
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ipaddress
import json
import math
from pathlib import Path
import socket
import subprocess
import threading
import time
from urllib.parse import parse_qs, urlsplit


def local_hosts(host):
    if host not in ("", "0.0.0.0"):
        return [host]
    try:
        addresses = subprocess.check_output(["hostname", "-I"], timeout=1, text=True).split()
    except (OSError, subprocess.SubprocessError):
        addresses = []
    hosts = []
    for entry in addresses:
        try:
            ip = ipaddress.ip_address(entry)
        except ValueError:
            continue
        if ip.version == 4 and not ip.is_loopback:
            hosts.append(entry)
    return (hosts or [socket.gethostname().split(".")[0]+".local"]) + ["127.0.0.1"]


class RangePreview:
    def __init__(self, host="0.0.0.0", port=8767):
        self.host, self.port = host, port
        self.lock = threading.Lock()
        self.seq = 0
        self.image = self.jpeg = self.stamp = self.received = None
        self.corners = self.text = self.distance_cm = None
        self.message = self.detail = ""
        self.server = self.thread = None

    def stage(self, distance_cm=None, message=""):
        with self.lock:
            self.distance_cm, self.message = distance_cm, message

    def status(self, message):
        with self.lock:
            self.detail = message

    @staticmethod
    def _stamp(stamp):
        return tuple(stamp) if isinstance(stamp, (list, tuple)) else stamp

    @staticmethod
    def _corners(points):
        if points is None:
            return None
        points = [[float(x), float(y)] for x, y in points]
        if len(points) != 4 or not all(math.isfinite(n) for pt in points for n in pt):
            return None
        return points

    def frame(self, image, stamp=None, *, corners=None, text=None):
        points = self._corners(corners)
        stamp = self._stamp(stamp)
        with self.lock:
            # A repeated ROS image cannot make an unplugged camera look live.
            if stamp is not None and self.stamp == stamp:
                if points is not None:
                    self.corners, self.text = points, text
                return
            self.image = image.copy()
            self.jpeg = None
            self.stamp, self.received = stamp, time.monotonic()
            self.seq += 1
            self.corners, self.text = points, text if points else None
            self.detail = ""

    def detection(self, stamp, corners, text=None):
        with self.lock:
            if stamp is not None and self.image is not None and self._stamp(stamp) == self.stamp:
                self.corners = self._corners(corners)
                self.text = text if self.corners else None

    def snapshot(self, since=None):
        import cv2

        with self.lock:
            image, jpeg, seq = self.image, self.jpeg, self.seq
            age = None if self.received is None else time.monotonic() - self.received
            if self.detail:
                status = "error"
            elif age is None:
                status = "waiting"
            else:
                status = "stale" if age > 2 else "live"
            state = dict(seq=seq, jpeg=None, width=0, height=0, corners=self.corners,
                         text=self.text, distance_cm=self.distance_cm, message=self.message,
                         status=status, detail=self.detail, age_s=age)
        if image is None:
            return state
        state["height"], state["width"] = image.shape[:2]
        if since == seq:
            return state
        if jpeg is None:
            ok, buffer = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 85])
            if not ok:
                state.update(status="error", detail="无法编码相机预览图")
                return state
            jpeg = base64.b64encode(buffer).decode("ascii")
            with self.lock:
                if self.seq == seq:
                    self.jpeg = jpeg
        state["jpeg"] = jpeg
        return state

    def __enter__(self):
        page = Path(__file__).with_suffix(".html").read_bytes()
        preview = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                route = urlsplit(self.path)
                if route.path in ("/", "/index.html"):
                    payload, kind = page, "text/html; charset=utf-8"
                elif route.path == "/state.json":
                    raw = parse_qs(route.query).get("since", [""])[0]
                    try:
                        since = int(raw)
                    except ValueError:
                        since = None
                    state = preview.snapshot(since)
                    payload = json.dumps(state, ensure_ascii=False, allow_nan=False).encode()
                    kind = "application/json; charset=utf-8"
                else:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                try:
                    self.wfile.write(payload)
                except (BrokenPipeError, ConnectionResetError):
                    pass  # The operator closed the preview.

            def log_message(self, *args):
                pass

        try:
            self.server = ThreadingHTTPServer((self.host, self.port), Handler)
        except OSError as exc:
            if self.port == 0 or exc.errno != errno.EADDRINUSE:
                raise
            self.server = ThreadingHTTPServer((self.host, 0), Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        urls = [f"http://{host}:{self.port}/" for host in local_hosts(self.host)]
        print("标定相机网页 " + "  ".join(urls), flush=True)
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

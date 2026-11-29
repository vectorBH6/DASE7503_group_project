#!/usr/bin/env python3
"""Capture local key presses and releases and forward them to the Pi teleop over SSH."""

import argparse
import json
from collections import deque
from contextlib import closing
from http.client import HTTPConnection, HTTPException
from io import BytesIO
import queue
import re
import shlex
import socket
import subprocess
import threading
import time

try:
    import tkinter as tk
    from tkinter import ttk
except ImportError:
    raise SystemExit("请在键盘所在的电脑安装 Tk（Ubuntu 软件包 python3-tk）。") from None


HEARTBEAT_MS = 50
REPEAT_PAIR_MS = 8  # Tk can deliver a synthetic release/press pair in separate event-loop turns.
KEYS = set("wasdqeghtyxzc?jkn") | {"space"}
READY_LINE = re.compile(r"KEY_EVENTS_READY ([0-9a-f]{16})")
PREVIEW_SIZE = (640, 360)
PREVIEW_STALE_S = 2.0


def read_remote(stream, messages):
    with stream:
        for line in stream:
            message = line.rstrip("\r\n")
            if message:
                messages.put(message)
            if not READY_LINE.fullmatch(message):
                print(line, end="", flush=True)
    messages.put(None)


def write_remote(stream, outgoing):
    try:
        with stream:
            while True:
                packet = outgoing.get()
                if packet is None:
                    return
                stream.write(packet)
                stream.flush()
    except (BrokenPipeError, OSError):
        pass  # SSH exit and the Pi heartbeat timeout also end this session.


def fetch_preview(port, path):
    with closing(HTTPConnection("127.0.0.1", port, timeout=1)) as connection:
        connection.request("GET", path)
        response = connection.getresponse()
        return response.status, response.read()


def read_camera(port, latest, stopped):
    try:
        from PIL import Image
    except ImportError:
        latest.append((0, None, "相机预览需要 Pillow，请在遥控电脑安装 python3-pil。"))
        return
    check_status_at = 0.0
    while not stopped.is_set():
        requested = time.monotonic()
        try:
            status, frame = fetch_preview(port, "/frame")
            if status == 200 and requested >= check_status_at:
                # An already-running older viewer serves the last JPEG even after camera loss.
                health, body = fetch_preview(port, "/status")
                if health == 200 and json.loads(body)["camera_ok"]:
                    check_status_at = requested + 1.0
                else:
                    status = 503
            if status == 200:
                with Image.open(BytesIO(frame), formats=("JPEG",)) as image:
                    image.thumbnail(PREVIEW_SIZE)
                    pixels = BytesIO()
                    image.convert("RGB").save(pixels, format="PPM")
                update = (requested, pixels.getvalue(), "")
            elif status == 503:
                update = (0, None, "")
            else:
                update = (0, None, f"预览服务返回 HTTP {status}，正在重试…")
        except (OSError, HTTPException, ValueError, KeyError, TypeError):
            update = (0, None, "相机预览未连接，正在重试…")
        latest.append(update)
        stopped.wait(0.12 if update[1] is not None else 1.0)


class CameraPreview:
    def __init__(self, window, port):
        panel = ttk.Frame(window, width=PREVIEW_SIZE[0], height=PREVIEW_SIZE[1])
        panel.pack()
        panel.pack_propagate(False)
        self.label = ttk.Label(panel, anchor="center", text="等待树莓派相机画面…")
        self.label.pack(fill="both", expand=True)
        self.photo = None
        self.frame_at = 0.0
        self.latest = deque(maxlen=1)
        self.stopped = threading.Event()
        threading.Thread(target=read_camera, args=(port, self.latest, self.stopped), daemon=True).start()

    def refresh(self):
        now = time.monotonic()
        if self.latest:
            requested, pixels, status = self.latest.pop()
            if pixels is not None and now - requested < PREVIEW_STALE_S:
                try:
                    self.photo = tk.PhotoImage(master=self.label, data=pixels, format="PPM")
                    self.label.configure(image=self.photo, text="")
                    self.frame_at = requested
                    return
                except tk.TclError:
                    status = "相机画面显示失败，正在重试…"
        elif self.photo is not None and now - self.frame_at >= PREVIEW_STALE_S:
            status = ""
        else:
            return
        if not status:
            status = "相机画面已中断，等待新画面…" if self.frame_at else "等待树莓派相机画面…"
        self.label.configure(image="", text=status)
        self.photo = None


class RemoteKeyboard:
    def __init__(self, window, process, lift_scan, preview_port=None):
        self.window = window
        self.process = process
        self.lift_scan = lift_scan
        self.outgoing = queue.Queue(maxsize=16)
        self.messages = queue.SimpleQueue()
        self.output_closed = False
        self.ready = False
        self.focused = False
        self.down = set()
        self.pending_releases = {}
        self.status = tk.StringVar(value="请在终端完成 SSH 登录，等候树莓派连接底盘。")
        self.feedback = tk.StringVar()
        window.title("树莓派键盘遥控")
        ttk.Label(window, textvariable=self.status, padding=12).pack()
        self.preview = CameraPreview(window, preview_port) if preview_port is not None else None
        if lift_scan and self.preview is None:
            ttk.Label(window, text="无法打开本机预览端口，键盘遥控仍可使用。").pack()
        strafe_keys, turn_keys = ("A/D", "Q/E") if lift_scan else ("Q/E", "A/D")
        controls = (f"W/S 前后    {strafe_keys} 左右平移    {turn_keys} 左右转向\n"
                    "G/H 平移加减速    T/Y 转向加减速\n"
                    "X / 空格 停车    Z 急停    C 解除急停")
        if lift_scan:
            controls += "\nJ 举升    K 放下    N 扫码"
        ttk.Label(window, text=controls, padding=12, justify="center").pack()
        ttk.Label(window, textvariable=self.feedback, wraplength=440, padding=8).pack()
        window.bind("<KeyPress>", self.press)
        window.bind("<KeyRelease>", self.release)
        window.bind("<Control-c>", lambda event: window.destroy())
        window.bind("<FocusIn>", self.focus_in)
        window.bind("<FocusOut>", self.focus_out)
        window.bind("<Button-1>", lambda event: window.focus_set())
        threading.Thread(target=write_remote, args=(process.stdin, self.outgoing), daemon=True).start()
        threading.Thread(target=read_remote, args=(process.stdout, self.messages), daemon=True).start()
        self.poll()

    def send(self, packet):
        try:
            self.outgoing.put_nowait(packet)
        except queue.Full:
            # A stalled SSH pipe must not accumulate driving commands.
            self.ready = False
            if self.process.poll() is None:
                self.process.terminate()

    def poll(self):
        token = None
        while True:
            try:
                message = self.messages.get_nowait()
            except queue.Empty:
                break
            if message is None:
                self.output_closed = True
                break
            ready = READY_LINE.fullmatch(message)
            if ready:
                token = ready.group(1)
                if not self.ready:
                    self.feedback.set("停车时按 H 可检查按键连接，此处会显示树莓派返回的平移速度。")
            else:
                self.feedback.set("树莓派回执：" + message)
        result = self.process.poll()
        if result is not None:
            self.ready = False
            self.status.set(f"SSH 会话已结束（{result}）。请查看终端输出。")
            if self.preview is not None:
                self.preview.stopped.set()
                self.preview.label.configure(image="", text="相机预览连接已关闭。")
                self.preview = None
            if not self.output_closed:
                self.window.after(HEARTBEAT_MS, self.poll)
            return
        if token is not None:
            # Keep held keys in self.down across a new handshake; only a fresh press can drive.
            self.ready = True
            self.status.set("已连接底盘。点击窗口，按字母 W/S/Q/E/A/D 控制。")
            self.send(f"={token}\n.\n")
        elif self.ready:
            self.send(".\n")
        self.window.after(HEARTBEAT_MS, self.poll)
        if self.preview is not None:
            self.preview.refresh()

    @staticmethod
    def key(event):
        name = event.keysym.lower()
        return "?" if name == "question" else name

    def press(self, event):
        key = self.key(event)
        # Ignore Ctrl, Alt and desktop shortcuts; keep Shift for '?'.
        if key not in KEYS or event.state & (0x04 | 0x08 | 0x40 | 0x20000):
            return
        previous = self.pending_releases.pop(key, None)
        if previous:
            timestamp, callback = previous
            self.window.after_cancel(callback)
            if (event.time - timestamp) % (1 << 32) <= REPEAT_PAIR_MS:
                return
            self.finish_release(key)
        if key not in self.down:
            self.down.add(key)
            if self.ready and self.focused:
                self.send(f"+{key}\n")

    def finish_release(self, key):
        self.pending_releases.pop(key, None)
        self.down.discard(key)
        if self.ready:
            self.send(f"-{key}\n")

    def release(self, event):
        key = self.key(event)
        if key in self.down and key not in self.pending_releases:
            callback = self.window.after(REPEAT_PAIR_MS, self.finish_release, key)
            self.pending_releases[key] = event.time, callback

    def focus_in(self, event):
        self.focused = True
        if self.ready:
            self.status.set("已就绪。若刚在窗口外松键，请在窗口内松开并重新按下。"
                            if self.down else "已连接底盘。按住字母 W/S/Q/E/A/D 控制，松键停车。")

    def focus_out(self, event):
        self.focused = False
        if self.ready:
            self.send("!\n")
            self.status.set("窗口失焦，已发停车指令。点击此窗口恢复键盘控制。")

    def close(self):
        self.ready = False
        if self.preview is not None:
            self.preview.stopped.set()
        if self.process.poll() is None:
            self.send("!\n")
            self.send(None)  # Deliver stop, then EOF to the remote reader.
            try:
                self.process.wait(timeout=6 if self.lift_scan else 1)
            except subprocess.TimeoutExpired:
                self.process.terminate()
                self.process.wait()


def main():
    parser = argparse.ArgumentParser(description="在有键盘的电脑上运行，通过 SSH 控制树莓派。")
    parser.add_argument("host", help="树莓派 SSH 地址，例如 pi@192.168.43.111")
    parser.add_argument("--lift-scan", action="store_true", help="显示实时相机画面，并启用举升与扫码按键")
    args = parser.parse_args()
    try:
        window = tk.Tk()
    except tk.TclError as exc:
        raise SystemExit(f"请在有桌面和键盘的电脑上运行此脚本（{exc}）") from None
    script = "keyboard_lift_scan.py" if args.lift_scan else "keyboard_teleop.py"
    remote = ("source /opt/ros/jazzy/setup.bash && cd ~/microros_ws && "
              "source install/local_setup.bash && export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp && "
              f"exec /usr/bin/python3 -u exmaple/{script} --key-events")
    ssh = ["ssh", "-T"]
    preview_port = None
    if args.lift_scan:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
                listener.bind(("127.0.0.1", 0))
                preview_port = listener.getsockname()[1]
        except OSError:
            pass  # The control connection can still run without a preview.
        if preview_port is not None:
            ssh.extend(["-L", f"127.0.0.1:{preview_port}:127.0.0.1:8765"])
    try:
        process = subprocess.Popen(
            [*ssh, "--", args.host, "bash -c " + shlex.quote(remote) + " 2>&1"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
        )
    except OSError as exc:
        raise SystemExit(f"无法启动 ssh（{exc}）") from None
    keyboard = None
    try:
        keyboard = RemoteKeyboard(window, process, args.lift_scan, preview_port)
        window.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        if keyboard is not None:
            keyboard.close()
        else:
            process.kill()
            process.wait()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""在电脑的一个终端连接树莓派，启动键盘遥控并打开视觉网页。"""

import argparse
import base64
from datetime import datetime
import gzip
import json
import os
from pathlib import Path
import secrets
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request


HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def read_status(port):
    try:
        with HTTP.open(f'http://127.0.0.1:{port}/status', timeout=0.8) as response:
            value = json.load(response)
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError, urllib.error.URLError):
        return {}


def check_port(port, machine='电脑'):
    try:
        with socket.socket() as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(('127.0.0.1', port))
    except OSError as exc:
        raise RuntimeError(f'{machine}的 127.0.0.1:{port} 已占用或不可用：{exc}') from exc


def agent_running():
    for path in Path('/proc').glob('[0-9]*/cmdline'):
        try:
            args = path.read_bytes().decode(errors='replace').split('\0')
            if any(Path(arg).name == 'micro_ros_agent' for arg in args[:5]):
                return True
        except OSError:
            continue
    return False


class RemoteSession:
    def __init__(self, options):
        self.options = options
        self.children = []
        self.teleop = None
        self.stopping = False
        self.stop_signal = None

    def signal_stop(self, signum, _frame):
        self.stopping = True
        self.stop_signal = signum

    def start(self, name, command, env=None):
        with (self.run_dir / f'{name}.log').open('w') as log:
            child = subprocess.Popen(command, stdin=subprocess.DEVNULL,
                                     stdout=log, stderr=subprocess.STDOUT,
                                     start_new_session=True, env=env)
        self.children.append((name, child))

    def check_children(self):
        if self.stopping:
            raise InterruptedError('收到退出指令')
        for name, child in self.children:
            if child.poll() is not None:
                log = self.run_dir / f'{name}.log'
                tail = '\n'.join(log.read_text(errors='replace').splitlines()[-8:])
                raise RuntimeError(f'{name} 已退出，日志：{log}\n{tail}')

    def close(self):
        # 遥控器先执行原有的 stop()，随后停止本轮创建的后台进程组。
        if self.teleop is not None and self.teleop.poll() is None:
            # 终端 Ctrl+C 已同时发给前台遥控进程，避免再次打断它的收尾。
            if self.stop_signal != signal.SIGINT:
                self.teleop.send_signal(signal.SIGINT)
            try:
                self.teleop.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.teleop.terminate()
                try:
                    self.teleop.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    self.teleop.kill()
                    self.teleop.wait()
        for sig, timeout in ((signal.SIGINT, 2), (signal.SIGTERM, 1), (signal.SIGKILL, 1)):
            for _name, child in self.children:
                try:
                    os.killpg(child.pid, sig)
                except ProcessLookupError:
                    pass
            deadline = time.monotonic() + timeout
            for _name, child in self.children:
                try:
                    child.wait(timeout=max(0.01, deadline - time.monotonic()))
                except subprocess.TimeoutExpired:
                    pass

    def run(self, view_source):
        # 此函数仅在已加载 Jazzy 和 microros_ws 环境的树莓派进程中运行。
        import fcntl
        import termios
        import rclpy
        from chassis_interfaces.msg import ChassisStatus
        from rclpy.node import Node

        vision = Path(self.options['vision_dir']).expanduser().resolve()
        workspace = Path(self.options['workspace']).expanduser().resolve()
        teleop_path = workspace / 'exmaple' / 'keyboard_lift_scan.py'
        for path in (vision / 'vision.sh',
                     vision / 'DASE7503_QR_Vision_single' / 'scan_node.py',
                     teleop_path, teleop_path.with_name('keyboard_teleop.py')):
            if not path.is_file():
                raise RuntimeError(f'树莓派缺少文件：{path}')
        if not sys.stdin.isatty():
            raise RuntimeError('遥控需要交互式终端，请从电脑终端运行本脚本')
        try:
            check_port(8765, '树莓派')
        except RuntimeError as exc:
            raise RuntimeError(f'{exc}\n请在树莓派执行 ss -ltnp "sport = :8765" '
                               '查看占用者，并停止不再使用的视觉程序。') from exc
        with (vision / '.manual_vision.lock').open('a') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise RuntimeError('另一份一键遥控程序正在运行') from exc
            root = vision / 'debug_runs'
            root.mkdir(exist_ok=True)
            self.run_dir = Path(tempfile.mkdtemp(prefix=datetime.now().strftime('%Y%m%d_%H%M%S_'),
                                                 dir=root))
            results = self.run_dir / 'results'
            results.mkdir()
            view_path = self.run_dir / 'vision_view.py'
            view_path.write_text(view_source, encoding='utf-8')
            print(f'本轮目录：{self.run_dir}', flush=True)
            rclpy.init(signal_handler_options=rclpy.SignalHandlerOptions.NO)
            probe = Node('manual_vision_launcher')
            self.chassis_at = 0.0

            def on_chassis(_message):
                self.chassis_at = time.monotonic()

            probe.create_subscription(ChassisStatus, '/chassis/status', on_chassis, 10)
            try:
                # 给 DDS 发现已有节点的时间，发现冲突时退出，不处理其他会话。
                deadline = time.monotonic() + 2
                while time.monotonic() < deadline:
                    self.check_children()
                    rclpy.spin_once(probe, timeout_sec=0.1)
                if (probe.get_publishers_info_by_topic('/camera/image_raw') or
                        probe.get_subscriptions_info_by_topic('/vision/scan') or
                        probe.get_publishers_info_by_topic('/cmd_vel')):
                    raise RuntimeError('发现已有相机、扫码或遥控节点；请先结束之前的会话')
                camera_args = [] if self.options['full_res'] else ['-p', 'width:=640', '-p', 'height:=360']
                self.start('camera', ['bash', str(vision / 'vision.sh'), 'camera', *camera_args])
                self.start('scan', ['bash', str(vision / 'vision.sh'), 'scan', '--ros-args',
                                    '-p', f'output_dir:={results}'])
                view_env = dict(os.environ, VISION_SESSION_ID=self.options['session_id'])
                self.start('view', ['/usr/bin/python3', '-u', str(view_path)], env=view_env)
                if self.chassis_at or agent_running():
                    print('复用已有底盘连接；等待最新状态。', flush=True)
                else:
                    device = Path(self.options['device'])
                    if not device.exists():
                        raise RuntimeError(f'找不到串口 {device}；用 --device 指定 ESP32 的实际端口')
                    self.start('agent', ['ros2', 'run', 'micro_ros_agent', 'micro_ros_agent',
                                         'serial', '--dev', str(device), '-b', '115200'])
                    print('已启动 Agent；若 ESP32 未自动连接，请按板上的复位键。', flush=True)
                deadline = time.monotonic() + self.options['timeout']
                announced = False
                while True:
                    self.check_children()
                    rclpy.spin_once(probe, timeout_sec=0.1)
                    status = read_status(8765)
                    camera_ok = (status.get('session_id') == self.options['session_id'] and
                                 status.get('camera_ok') is True)
                    if self.options.get('on_pi') and not announced and status.get('session_id') == self.options['session_id']:
                        print(f'请在连接本机的电脑浏览器打开 http://127.0.0.1:{self.options["port"]}', flush=True)
                        announced = True
                    chassis_ok = self.chassis_at > 0 and time.monotonic() - self.chassis_at < 1.5
                    scan_ok = bool(probe.get_subscriptions_info_by_topic('/vision/scan'))
                    if camera_ok and chassis_ok and scan_ok:
                        break
                    if time.monotonic() >= deadline:
                        raise RuntimeError(f'启动超时：相机={camera_ok}，底盘={chassis_ok}，扫码={scan_ok}；'
                                           f'请检查 {self.run_dir} 中的日志')
                print('画面和底盘已连接。点击本终端遥控；n 扫码，空格停止，Ctrl+C 退出。', flush=True)
                # 保留 stdin/TTY；为断线和结束信号增加原程序 finally 收尾的机会。
                wrapper = (
                    'import runpy,signal,sys\n'
                    'def stop(signum, frame):\n'
                    '    signal.signal(signum, signal.SIG_IGN)\n'
                    '    raise KeyboardInterrupt\n'
                    'for s in (signal.SIGTERM, signal.SIGHUP): signal.signal(s, stop)\n'
                    'path=sys.argv[1]; sys.path.insert(0,sys.argv[2]); sys.argv=[path]\n'
                    'runpy.run_path(path,run_name="__main__")\n'
                )
                # 丢弃等待连接期间误按的键，避免就绪后突然执行旧的方向输入。
                termios.tcflush(sys.stdin.fileno(), termios.TCIFLUSH)
                self.teleop = subprocess.Popen(['/usr/bin/python3', '-u', '-c', wrapper,
                                               str(teleop_path), str(teleop_path.parent)])
                while self.teleop.poll() is None:
                    self.check_children()
                    rclpy.spin_once(probe, timeout_sec=0.1)
                return 130 if self.stopping else self.teleop.returncode
            finally:
                self.close()
                probe.destroy_node()
                rclpy.try_shutdown()
                print(f'本轮已结束，结果和日志：{self.run_dir}', flush=True)


def remote_main(options, view_source):
    session = RemoteSession(options)
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, session.signal_stop)
    try:
        return session.run(view_source)
    except InterruptedError:
        return 130
    except Exception as exc:
        print(f'启动/运行失败：{exc}', file=sys.stderr, flush=True)
        return 1


def make_command(options, source, view_source):
    # 通过 SSH 命令参数发送代码；stdin 完整留给密码输入和键盘遥控。
    payload = {'source': source, 'view': view_source, 'options': options}
    encoded = base64.b64encode(gzip.compress(json.dumps(payload).encode())).decode()
    bootstrap = (
        'import base64,gzip,json;'
        f'p=json.loads(gzip.decompress(base64.b64decode({encoded!r})));'
        'ns={"__name__":"manual_vision_remote"};'
        'exec(compile(p["source"],"manual_vision.py","exec"),ns);'
        'raise SystemExit(ns["remote_main"](p["options"],p["view"]))'
    )
    # ~/ 在远端展开；其余路径和参数使用 shell 引号。
    workspace = options['workspace']
    if workspace.startswith('~/'):
        setup = '"$HOME"/' + shlex.quote(workspace[2:] + '/install/local_setup.bash')
    else:
        setup = shlex.quote(workspace + '/install/local_setup.bash')
    script = '\n'.join((
        'set -e', 'source /opt/ros/jazzy/setup.bash', f'source {setup}',
        f'export ROS_DOMAIN_ID={options["domain"]} RMW_IMPLEMENTATION=rmw_fastrtps_cpp PYTHONUNBUFFERED=1',
        'exec /usr/bin/python3 -u -c ' + shlex.quote(bootstrap),
    ))
    return 'exec bash -c ' + shlex.quote(script)


def open_when_ready(port, stopped, auto_open, session_id):
    while not stopped.is_set():
        status = read_status(port)
        if status.get('session_id') == session_id and 'camera_ok' in status and 'status' in status:
            url = f'http://127.0.0.1:{port}'
            print(f'\n可视化界面：{url}\n浏览器打开后，请点击终端进行遥控；n 扫码。', flush=True)
            if auto_open:
                opener = shutil.which('xdg-open') or shutil.which('open')
                if opener:
                    subprocess.Popen([opener, url], stdin=subprocess.DEVNULL,
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    print('请在浏览器中手动打开上面的地址。', flush=True)
            return
        stopped.wait(0.3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host', nargs='?', default='pi@172.20.10.3', help='树莓派 SSH 地址')
    parser.add_argument('--port', type=int, default=8765, help='电脑的网页端口，默认 8765')
    parser.add_argument('--device', default='/dev/ttyUSB0', help='ESP32 串口')
    parser.add_argument('--domain', type=int, default=0, help='统一使用的 ROS_DOMAIN_ID')
    parser.add_argument('--vision-dir', default='~/QR_scan_picture', help='树莓派视觉目录')
    parser.add_argument('--workspace', default='~/microros_ws', help='树莓派底盘工作区')
    parser.add_argument('--timeout', type=float, default=30, help='等待画面和底盘就绪的秒数')
    parser.add_argument('--full-res', action='store_true', help='使用 1280×720；默认 640×360')
    parser.add_argument('--no-browser', action='store_true', help='显示地址，不自动打开浏览器')
    parser.add_argument('--on-pi', action='store_true', help='在树莓派直接启动（电脑需用 SSH 转发端口）')
    parser.add_argument('--ros-ready', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if (not args.host or args.host.startswith('-') or any(c.isspace() for c in args.host)
            or not 1 <= args.port <= 65535 or not 0 <= args.domain <= 232
            or not 0 < args.timeout <= 300):
        parser.error('请检查 SSH 地址、端口、ROS Domain 和超时时间')
    if not sys.stdin.isatty():
        parser.error('请在交互式终端运行，不能通过管道输入')
    source_path = Path(__file__).resolve()
    view_path = source_path.with_name('vision_view.py')
    if not view_path.is_file():
        raise RuntimeError(f'请将更新后的 vision_view.py 放在本脚本旁边：{view_path}')
    if args.on_pi:
        if not args.ros_ready:
            setup = Path(args.workspace).expanduser() / 'install/local_setup.bash'
            script = ('set -e\nsource /opt/ros/jazzy/setup.bash\nsource ' + shlex.quote(str(setup)) +
                      f'\nexport ROS_DOMAIN_ID={args.domain} RMW_IMPLEMENTATION=rmw_fastrtps_cpp PYTHONUNBUFFERED=1\n'
                      'exec /usr/bin/python3 "$@"')
            os.execvp('bash', ['bash', '-c', script, 'manual_vision', str(source_path),
                               *sys.argv[1:], '--ros-ready'])
        options = dict(vars(args), session_id=secrets.token_hex(16))
        return remote_main(options, view_path.read_text(encoding='utf-8'))
    if args.ros_ready:
        parser.error('--ros-ready 仅用于树莓派启动流程')
    if not shutil.which('ssh'):
        parser.error('电脑没有找到 ssh 命令')
    check_port(args.port)
    options = dict(vars(args), session_id=secrets.token_hex(16))
    remote_command = make_command(options, source_path.read_text(encoding='utf-8'),
                                  view_path.read_text(encoding='utf-8'))
    command = ['ssh', '-tt', '-o', 'ExitOnForwardFailure=yes',
               '-o', 'ServerAliveInterval=5', '-o', 'ServerAliveCountMax=3',
               '-L', f'127.0.0.1:{args.port}:127.0.0.1:8765', args.host, remote_command]
    resolution = '1280×720' if args.full_res else '640×360'
    print(f'连接 {args.host}；视觉 {resolution}；按提示输入 SSH 密码。', flush=True)
    stopped = threading.Event()
    child = subprocess.Popen(command)
    watcher = threading.Thread(target=open_when_ready, args=(args.port, stopped, not args.no_browser,
                                                              options['session_id']),
                               daemon=True)
    watcher.start()
    try:
        return child.wait()
    except KeyboardInterrupt:
        child.terminate()
        try:
            child.wait(timeout=8)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
        return 130
    finally:
        stopped.set()
        watcher.join(timeout=1)


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError) as error:
        raise SystemExit(str(error)) from error

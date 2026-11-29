import contextlib
import io
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch


WORKSPACE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORKSPACE / "exmaple"))
import qr_distance
import rack_mission


def swept_post_gap(a, b, loaded, post):
    """Lower bound on rectangle-to-post separation throughout a turn or translation."""
    px, py, post_hx, post_hy = post
    hx, hy = 0.115, 0.185 if loaded else 0.115
    delta = math.remainder(b[2] - a[2], math.tau)
    travel = math.dist(a[:2], b[:2]) + math.hypot(hx, hy) * abs(delta)
    steps = max(1, math.ceil(travel / 0.002))
    minimum = math.inf
    for index in range(steps + 1):
        t = index / steps
        x, y = a[0] + t*(b[0]-a[0]), a[1] + t*(b[1]-a[1])
        yaw = a[2] + t*delta
        c, s = math.cos(yaw), math.sin(yaw)
        # A separating-axis gap is a lower bound on the physical edge distance.
        gaps = []
        for nx, ny in ((1,0), (0,1), (c,s), (-s,c)):
            car_extent = hx*abs(nx*c + ny*s) + hy*abs(-nx*s + ny*c)
            post_extent = post_hx*abs(nx) + post_hy*abs(ny)
            gaps.append(abs((x-px)*nx + (y-py)*ny) - car_extent - post_extent)
        minimum = min(minimum, max(gaps))
    return minimum - travel / (2*steps)


class StatusTimeoutTest(unittest.TestCase):
    def setUp(self):
        self.clock = self.enterContext(patch("rack_mission.time.monotonic", return_value=10.))
        self.robot = rack_mission.Robot.__new__(rack_mission.Robot)
        self.robot.cfg = {"status_timeout_s": 1.}
        self.robot.log = Mock()
        self.robot._owned = None
        self.robot._parked_timeout_id = None
        self.robot.require_lidar = False
        self.status = dict(action_id=56, last_command_id=56, action_state=2,
                           ACTION_IDLE=0, ACTION_RUNNING=1, ACTION_SUCCEEDED=2, ACTION_TIMED_OUT=4,
                           fault=0, emergency_stopped=False, x_m=1., y_m=2., yaw_rad=3.,
                           vx_mps=0., vy_mps=0., wz_rad_s=0.)
        self.robot._on_status(SimpleNamespace(**self.status))
        self.clock.return_value += 3.
        self.frames = []

        def spin(timeout):
            self.clock.return_value += timeout
            if self.frames:
                self.robot._on_status(SimpleNamespace(**{**self.status, **self.frames.pop(0)}))
        self.robot._spin = Mock(side_effect=spin)

    def test_two_reports_from_same_parked_action_restore_feedback(self):
        self.frames = [{}, {}]
        self.robot._health()
        self.assertEqual(self.robot._spin.call_count, 2)
        self.robot.log.assert_called_once_with("chassis_status_resumed", gap_s=3., action_id=56)

    def test_one_queued_report_cannot_mask_link_loss_after_arrival(self):
        self.frames = [{}]
        with self.assertRaisesRegex(RuntimeError, "底盘状态超时.*56 已完成"):
            self.robot.poll(0.)
        self.assertEqual(self.robot.log.call_args.kwargs["new_reports"], 1)

    def test_board_reset_while_parked_invalidates_odometry(self):
        self.frames = [{}, {"action_id": 0, "last_command_id": 0, "action_state": 0}]
        with self.assertRaisesRegex(RuntimeError, "停车状态已改变"):
            self.robot._health()

    def test_only_matching_stopped_timeout_can_refresh_parked_reports(self):
        self.status["action_state"] = 4
        self.robot.status = SimpleNamespace(**self.status)
        self.robot._parked_timeout_id = 55
        with self.assertRaisesRegex(RuntimeError, "底盘状态超时"):
            self.robot._health()
        self.robot._spin.assert_not_called()
        self.robot._parked_timeout_id = 56
        self.frames = [{}, {}]
        self.robot._health()
        self.assertEqual(self.robot._spin.call_count, 2)

    def test_no_grace_period_for_unconfirmed_motion(self):
        self.robot._owned = 56
        self.frames = [{}, {}]
        with self.assertRaisesRegex(RuntimeError, "底盘状态超时"):
            self.robot._health()
        self.robot._spin.assert_not_called()


class RobotOdometryTest(unittest.TestCase):
    def setUp(self):
        self.clock = self.enterContext(patch("rack_mission.time.monotonic", return_value=100.0))
        self.robot = rack_mission.Robot.__new__(rack_mission.Robot)
        self.robot.cfg = dict(rack_mission.DEFAULT_ROBOT)
        self.robot.start = (0.3, 1.0, math.radians(40))
        self.robot.anchor = self.robot._owned = None
        self.robot.log = Mock()
        self.robot._health = Mock()
        self.robot._read_imu = Mock(return_value=(7, math.radians(80)))
        self.feedback(2.3, -1.7, math.radians(-20))

    def feedback(self, x, y, yaw):
        self.robot._on_status(SimpleNamespace(
            x_m=x, y_m=y, yaw_rad=yaw, vx_mps=0., vy_mps=0., wz_rad_s=0.,
            action_state=0 if self.robot._owned is None else 1, ACTION_RUNNING=1))

    def travel(self, forward, left):
        raw = self.robot.status
        dx, dy = rack_mission.rotated(forward, left, raw.yaw_rad)
        self.feedback(raw.x_m + dx, raw.y_m + dy, raw.yaw_rad)

    def assert_pose(self, x, y, heading_deg):
        actual = self.robot.pose()
        for value, expected in zip(actual, (x, y, math.radians(heading_deg))):
            self.assertAlmostEqual(value, expected)

    def test_stopped_gyro_heading_applies_to_next_translation_only(self):
        robot = self.robot
        robot.capture_anchor()
        self.travel(0.21, 0.)
        x = robot.start[0] + 0.20 * math.cos(robot.start[2])
        y = robot.start[1] + 0.20 * math.sin(robot.start[2])
        self.assert_pose(x, y, 40)

        # Encoder yaw changed by 55 degrees while the IMU measured 50.
        self.clock.return_value += 1.
        self.feedback(robot.status.x_m, robot.status.y_m, math.radians(35))
        robot._read_imu.return_value = (7, math.radians(130))
        robot.sync_heading(force=True)
        self.assert_pose(x, y, 90)

        # At 90 degrees body-forward is field +Y and body-left is field -X.
        for request, wheel_forward, wheel_left, floor_forward, floor_left in (
                (1, 0.525, 0., 0.50, 0.), (2, 0., 0.088, 0., 0.08),
                (3, 0., -0.0385, 0., -0.035), (4, -0.273, 0., -0.26, 0.)):
            robot._owned = request
            self.travel(wheel_forward, wheel_left)
            x -= floor_left
            y += floor_forward
            self.assert_pose(x, y, 90)
            robot._owned = None
            self.feedback(robot.status.x_m, robot.status.y_m, robot.status.yaw_rad)
            for _ in range(2):
                robot.sync_heading(force=True)
                self.assert_pose(x, y, 90)

    def test_disabled_imu_uses_encoder_heading(self):
        robot = self.robot
        robot.cfg["imu_heading"] = False
        robot._read_imu.return_value = (None, None)
        robot.capture_anchor()
        self.feedback(robot.status.x_m, robot.status.y_m, math.radians(30))
        robot.sync_heading(force=True)
        self.travel(0.525, 0.088)
        self.assert_pose(robot.start[0] - 0.08, robot.start[1] + 0.50, 90)
        self.feedback(robot.status.x_m, robot.status.y_m, math.radians(-60))
        robot.sync_heading(force=True)
        self.travel(0., -0.88)
        self.assert_pose(robot.start[0] - 0.08, robot.start[1] + 0.50 - 0.80, 0)

    def test_independent_scales_convert_encoder_travel_along_body_axes(self):
        robot = self.robot
        robot.cfg.update(translation_scale_x=1.5, translation_scale_y=1.)
        robot.capture_anchor()
        self.travel(-0.30, -0.10)
        dx, dy = rack_mission.rotated(-0.20, -0.10, robot.start[2])
        self.assert_pose(robot.start[0] + dx, robot.start[1] + dy, 40)

    def connect_encoder_feedback(self):
        robot = self.robot
        robot._last_id = 0
        robot.carrying = robot.require_lidar = False
        robot.poll = robot.wait = Mock()
        robot.move_type = SimpleNamespace
        status = robot.status
        status.action_id = status.last_command_id = 0
        status.emergency_stopped = False
        status.fault = 0
        status.COMMAND_REJECTED, status.COMMAND_ACCEPTED, status.ACTION_SUCCEEDED = 0, 1, 2
        status.remaining_x_m = status.remaining_y_m = status.remaining_yaw_rad = 0.

        def acknowledge(msg):
            dx, dy = rack_mission.rotated(msg.dx_m, msg.dy_m, status.yaw_rad)
            status.x_m += dx
            status.y_m += dy
            status.yaw_rad += msg.dyaw_rad
            status.action_id = status.last_command_id = msg.request_id
            status.last_command_result = status.COMMAND_ACCEPTED
            status.action_state = status.ACTION_SUCCEEDED

        robot.move_pub = SimpleNamespace(publish=Mock(side_effect=acknowledge))

    def test_completed_translation_reuses_only_recent_stopped_heading(self):
        robot = self.robot
        self.connect_encoder_feedback()
        robot.capture_anchor()
        robot._read_imu.reset_mock()
        robot.move(0.02, 0., 0.)
        robot._read_imu.assert_not_called()
        self.assert_pose(robot.start[0] + 0.02*math.cos(robot.start[2]),
                         robot.start[1] + 0.02*math.sin(robot.start[2]), 40)

        # Age the heading during motion. Even a translation must now resample.
        def advance_clock(_):
            self.clock.return_value += 0.51

        robot.poll = Mock(side_effect=advance_clock)
        robot.move(0., 0.2, 0.)
        robot._read_imu.assert_called_once_with()
        robot.poll = Mock()
        robot._read_imu.reset_mock()
        # Even inside the cache's 0.1° band a completed turn must resample.
        robot.move(0., 0., math.radians(0.05))
        robot._read_imu.assert_called_once_with()

        # A C/D pre-fork strafe must also obtain a stopped gyro reading even
        # when the cached pose is recent and the encoder reports zero yaw.
        robot._read_imu.reset_mock()
        robot._read_imu.return_value = (7, math.radians(78))
        robot.move(0., -.035, 0., precision=True, verify_heading=True)
        self.assertAlmostEqual(math.degrees(robot.pose()[2]), 38.)
        robot._read_imu.assert_called_once_with()

    def test_fork_arrival_starts_lift_before_separate_imu_query(self):
        robot = self.robot
        self.connect_encoder_feedback()
        robot.capture_anchor()
        robot._read_imu.reset_mock()
        def motion_tick(_):
            self.clock.return_value += 1.
        robot.poll = Mock(side_effect=motion_tick)
        end = robot.move(0.50, 0., 0., docking=True)
        robot._read_imu.assert_not_called()
        self.assertAlmostEqual(end[0], robot.start[0] + .50 * math.cos(robot.start[2]))
        self.assertAlmostEqual(end[1], robot.start[1] + .50 * math.sin(robot.start[2]))
        self.assertAlmostEqual(end[2], robot.start[2])
        self.assertEqual(robot.move_pub.publish.call_args.args[0].max_linear_speed_mps, .18)

        robot.servo_type = SimpleNamespace
        robot._servo_id, robot._last_angle = 1, robot.cfg["down_angle_deg"]
        def accept(msg):
            robot._on_servo(SimpleNamespace(**vars(msg), accepted=True))
        robot.servo_pub = SimpleNamespace(publish=Mock(side_effect=accept))
        def read_during_lift():
            robot.servo_pub.publish.assert_called_once()
            self.clock.return_value += .3
            return 7, math.radians(80)
        robot._read_imu.side_effect = read_during_lift
        robot.servo(True)
        robot._read_imu.assert_called_once()
        raise_msg = robot.servo_pub.publish.call_args.args[0]
        self.assertEqual((raise_msg.angle_deg, raise_msg.speed_deg_s), (0, 108.0))
        self.assertAlmostEqual(robot.wait.call_args.args[0], 145/108 + 108/180 + .20 - .3)
        self.assertTrue(robot.carrying)
        robot.servo(False)
        down_msg = robot.servo_pub.publish.call_args.args[0]
        self.assertEqual((down_msg.angle_deg, down_msg.speed_deg_s), (145, 90.0))
        self.assertAlmostEqual(robot.wait.call_args.args[0], 145/90 + 90/180 + .20)
        self.assertFalse(robot.carrying)
        self.assertEqual(rack_mission.servo_speed(dict(robot.cfg, servo_deg_s=150.), True), 180.)
        robot.servo_pub.publish.reset_mock()
        robot._read_imu.side_effect = RuntimeError("IMU epoch changed")
        with self.assertRaisesRegex(RuntimeError, "IMU epoch"):
            robot.servo(True)
        robot.servo_pub.publish.assert_called_once()
        self.assertTrue(robot.carrying)
        self.assertIsNone(robot._last_angle)

    def test_relative_move_scales_signed_translations_and_preserves_turns(self):
        robot = self.robot
        self.connect_encoder_feedback()
        robot.sync_heading = Mock()
        robot.pose = Mock(return_value=robot.start)
        for dx, dy, yaw, wheel_dx, wheel_dy in (
                (0., -0.035, 0., 0., -0.0385), (0., 0.80, 0., 0., 0.88),
                (0.50, 0., 0., 0.525, 0.), (-0.26, 0., 0., -0.273, 0.),
                (-0.70, 0.14, 0., -0.735, 0.154),
                (0., 0., 0.5, 0., 0.)):
            with self.subTest(dx=dx, dy=dy, yaw=yaw):
                robot.move(dx, dy, yaw)
                msg, = robot.move_pub.publish.call_args.args
                self.assertAlmostEqual(msg.dx_m, wheel_dx)
                self.assertAlmostEqual(msg.dy_m, wheel_dy)
                self.assertEqual(msg.dyaw_rad, yaw)
                self.assertEqual(msg.max_linear_speed_mps, robot.cfg["linear_mps"])

        robot.cfg.update(translation_scale_x=1.5, translation_scale_y=1.)
        robot.move(0.20, 0., 0.)
        self.assertAlmostEqual(robot.move_pub.publish.call_args.args[0].dx_m, 0.30)
        robot.move(0., -0.10, 0.)
        self.assertAlmostEqual(robot.move_pub.publish.call_args.args[0].dy_m, -0.10)

    def test_turnaround_publishes_one_combined_goal_then_reads_imu(self):
        robot = self.robot
        self.connect_encoder_feedback()
        robot.sync_heading = Mock()
        robot.pose = Mock(return_value=robot.start)
        robot.move(0., 0.43, math.pi, turnaround=True)
        msg, = robot.move_pub.publish.call_args.args
        robot.move_pub.publish.assert_called_once()
        self.assertAlmostEqual(msg.dy_m, 0.43 * robot.cfg["translation_scale_y"])
        self.assertEqual(msg.dx_m, 0.)
        self.assertAlmostEqual(msg.dyaw_rad, math.pi)
        self.assertAlmostEqual(msg.max_angular_speed_rad_s, math.radians(robot.cfg["turnaround_deg_s"]))
        robot.sync_heading.assert_called_with(force=True)
        for dx, dy, dyaw, options in ((0.2, 0.2, 0., {}), (0.2, 0., 0.5, {}),
                                      (0.2, 0.02, 0., {"docking": True})):
            with self.subTest(dx=dx, dy=dy, yaw=dyaw), self.assertRaises(ValueError):
                robot.move(dx, dy, dyaw, **options)
        robot.carrying = True
        with self.assertRaises(ValueError):
            robot.move(-.75, .415, math.pi)
        robot.move_pub.publish.reset_mock()
        robot.sync_heading.reset_mock()
        robot.move(-.75, .415, math.pi, turnaround=True)
        msg, = robot.move_pub.publish.call_args.args
        robot.move_pub.publish.assert_called_once()
        self.assertAlmostEqual(msg.dx_m, -.75 * robot.cfg["translation_scale_x"])
        self.assertAlmostEqual(msg.dy_m, .415 * robot.cfg["translation_scale_y"])
        self.assertAlmostEqual(msg.dyaw_rad, math.pi)
        self.assertAlmostEqual(msg.max_linear_speed_mps, robot.cfg["loaded_turn_mps"])
        self.assertAlmostEqual(msg.max_angular_speed_rad_s, math.radians(robot.cfg["angular_deg_s"]))
        robot.sync_heading.assert_called_with(force=True)

    def test_short_right_move_reports_firmware_timeout_and_terminal_odometry(self):
        robot = self.robot
        robot.cfg["precision_mps"] = .10  # Speed in the recorded action 8.
        self.connect_encoder_feedback()
        robot._last_id = 7
        robot.capture_anchor()
        status = robot.status
        status.ACTION_CANCELLED, status.ACTION_TIMED_OUT, status.ACTION_FAULT = 3, 4, 5
        states = iter((status.ACTION_RUNNING, status.ACTION_TIMED_OUT))

        def report(_):
            self.clock.return_value += .1
            status.action_state = next(states)
            status.remaining_x_m, status.remaining_y_m = -.0024, -.0076
            status.remaining_yaw_rad = math.radians(.7)

        robot.poll = Mock(side_effect=report)
        with self.assertRaisesRegex(rack_mission.StoppedTranslationTimeout,
                                    r"动作 8 执行超时.*8\.4 s.*8\.0 mm.*\+0\.7°"):
            robot.move(0., -.035, 0., precision=True)
        robot.move_pub.publish.assert_called_once()
        msg = robot.move_pub.publish.call_args.args[0]
        self.assertAlmostEqual(msg.dy_m, -.0385)
        self.assertEqual(msg.timeout_ms, 8385)
        samples = [c.kwargs["action_state"] for c in robot.log.call_args_list if c.args == ("odometry",)]
        self.assertEqual(samples, [status.ACTION_RUNNING, status.ACTION_TIMED_OUT])

    def test_translation_timeout_error_uses_floor_displacement_and_signed_yaw(self):
        robot = self.robot
        self.connect_encoder_feedback()
        robot.capture_anchor()
        robot._last_id = 20
        status = robot.status
        status.ACTION_CANCELLED, status.ACTION_TIMED_OUT, status.ACTION_FAULT = 3, 4, 5
        start_x, start_y, start_yaw = status.x_m, status.y_m, status.yaw_rad

        def report(_):
            status.action_state = status.ACTION_TIMED_OUT
            target = (.00661, -.07967)
            remaining = (.0025, -.009)
            wheel_x, wheel_y = rack_mission.rotated(
                (target[0]-remaining[0])*robot.cfg["translation_scale_x"],
                (target[1]-remaining[1])*robot.cfg["translation_scale_y"], start_yaw)
            status.x_m, status.y_m = start_x+wheel_x, start_y+wheel_y
            status.remaining_x_m, status.remaining_y_m = rack_mission.rotated(
                remaining[0]*robot.cfg["translation_scale_x"],
                remaining[1]*robot.cfg["translation_scale_y"], start_yaw)
            status.remaining_yaw_rad = math.radians(-.4)
            robot._on_status(status)

        robot.poll = Mock(side_effect=report)
        with self.assertRaises(rack_mission.StoppedTranslationTimeout) as result:
            robot.move(.00661, -.07967, 0.)
        self.assertEqual(result.exception.request_id, 21)
        self.assertAlmostEqual(result.exception.position_error_m, math.hypot(.0025, .009))
        self.assertAlmostEqual(result.exception.yaw_error_rad, math.radians(-.4))
        self.assertEqual(robot._parked_timeout_id, 21)
        self.assertIsNone(robot._owned)
        robot.move_pub.publish.assert_called_once()

    def test_other_terminal_failures_are_not_stopped_translations(self):
        robot = self.robot
        self.connect_encoder_feedback()
        robot.capture_anchor()
        status = robot.status
        status.ACTION_CANCELLED, status.ACTION_TIMED_OUT, status.ACTION_FAULT = 3, 4, 5
        for state, yaw, speed in ((4, 0., .04), (4, .2, 0.), (3, 0., 0.), (5, 0., 0.)):
            with self.subTest(state=state, yaw=yaw, speed=speed):
                def report(_):
                    status.action_state, status.vy_mps = state, speed
                robot.poll = Mock(side_effect=report)
                with self.assertRaises(RuntimeError) as result:
                    robot.move(0., 0. if yaw else -.08, yaw)
                self.assertNotIsInstance(result.exception, rack_mission.StoppedTranslationTimeout)
                self.assertIsNone(robot._parked_timeout_id)


class DefaultRackMissionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        root = Path(directory.name)
        cls.metric_config = root / "metric.json"
        field = json.loads((WORKSPACE / "field.json").read_text())
        field["task"]["pixel_dock"] = None
        field["vision"]["mount"] = dict(rack_mission.PREVIEW_MOUNT)
        field["vision"]["intrinsics"] = rack_mission.planning_camera_intrinsics(field)
        cls.metric_config.write_text(json.dumps(field))

        def run_mission(config, output):
            result = subprocess.run(
                [sys.executable, "-B", "exmaple/rack_mission.py", "simulate", "--no-lidar",
                 "--config", str(config), "--output", str(output)],
                cwd=WORKSPACE, capture_output=True, text=True, timeout=30)
            if result.returncode:
                raise AssertionError(result.stdout + result.stderr)
            run, = output.iterdir()
            return run, [json.loads(row) for row in (run / "events.jsonl").read_text().splitlines()]

        run, cls.events = run_mission("field.json", root / "pixel-course")
        metric_run, cls.metric_events = run_mission(cls.metric_config, root / "metric-course")
        cls.cfg = json.loads((run / "config.json").read_text())
        html = (run / "navigation.html").read_text()
        cls.route = json.loads(re.search(r'id="route-data">(.*?)</script>', html, re.S).group(1))
        html = (metric_run / "navigation.html").read_text()
        cls.metric_route = json.loads(re.search(r'id="route-data">(.*?)</script>', html, re.S).group(1))

    def test_delivery_and_qr_observations(self):
        drops = [(e["rack"], e["slot"]) for e in self.events if e["event"] == "delivered"]
        self.assertEqual(drops, [("A", 1), ("B", 2), ("C", 4), ("D", 3)])
        centres = [[2.75, 1.19], [2.75, 0.72], [2.46, 1.19], [2.46, 0.72]]
        self.assertEqual(self.cfg["field"]["drop_centers_m"], centres)
        field = self.cfg["field"]
        px, py, post_half_depth, post_half_width = field["fixed_posts_m"]["END"]
        width, depth = field["rack_width_m"], field["rack_depth_m"]
        a, b, d, c = centres
        self.assertAlmostEqual(a[0] - depth/2 - (px + post_half_depth), 0.35)
        self.assertAlmostEqual(py - post_half_width - (a[1] + width/2), 0.20)
        self.assertAlmostEqual(a[1] - b[1] - width, 0.10)
        self.assertAlmostEqual(d[1] - c[1] - width, 0.10)
        self.assertAlmostEqual(a[0] - d[0], 0.29)
        for event in (e for e in self.events if e["event"] == "delivered"):
            self.assertLess(math.dist(event["center"], centres[event["slot"]-1]), 0.02)
        stations = [e for e in self.events if e["event"] == "station_verified"]
        self.assertEqual([e["station"] for e in stations], ["START", "END"])
        for station in stations:
            with self.subTest(station=station["station"]):
                self.assertEqual(station["verification"], "qr_at_map_pose")
                self.assertNotIn("color", station)
                self.assertNotIn("lens_distance_m", station)
                self.assertNotIn("measured_qr_m", station)
                self.assertNotIn("measured_post_m", station)
        metric_stations = [e for e in self.metric_events if e["event"] == "station_verified"]
        self.assertEqual([e["station"] for e in metric_stations], ["START", "END"])
        for station in metric_stations:
            self.assertNotIn("color", station)
            self.assertAlmostEqual(station["lens_distance_m"], 0.28, delta=0.05)

    def test_long_reverse_commands_use_normal_x_scale(self):
        target_rack = None
        long_returns = []
        for row in self.events:
            if row["event"] == "stage":
                target_rack = row.get("rack") if row["stage"] == "前往货架" else None
                if row["stage"] == "退叉" and row["rack"] == "B":
                    target_rack = "C"
            elif (row["event"] == "move_sent" and target_rack in ("B", "C")
                  and row["target_forward_m"] < -1.0):
                long_returns.append(target_rack)
                self.assertAlmostEqual(row["dx_m"], 1.05 * row["target_forward_m"])
        self.assertEqual(long_returns, ["B", "C"])

    def test_transit_to_a_keeps_small_body_axis_component(self):
        # Actual start of the last lateral leg into A. At 1.1 degrees of yaw
        # this field waypoint needs 1.19 cm of forward travel at the same time.
        cfg = rack_mission.load_config(WORKSPACE/"field.json")
        cfg["field"]["start_pose"] = [1.401904, 1.050486, math.radians(1.1)]
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        robot = rack_mission.SimRobot(cfg, Mock())
        mission = rack_mission.Mission(cfg, field, robot, None, Mock())
        goal = (1.4058, 1.465)
        with patch.object(robot, "move", wraps=robot.move) as move:
            mission.move_to(goal, transit=True)
        move.assert_called_once()
        forward, left, turn = move.call_args.args
        self.assertTrue(0.011 < forward < 0.012)
        self.assertGreater(left, 0.41)
        self.assertEqual(turn, 0.)
        self.assertLess(math.dist(robot.pose()[:2], goal), 1e-5)

    def test_unloaded_withdrawal_clears_each_rack_before_strafing_or_turning(self):
        legs = self.route["legs"]
        for i, release in enumerate(self.events):
            if release["event"] != "delivered":
                continue
            rack = release["rack"]
            with self.subTest(rack=rack):
                index = next(n for n, leg in enumerate(legs) if leg.get("action") == "drop" and leg["rack"] == rack)
                approach, placed, withdraw, following = legs[index-1:index+3]
                parked, = placed["points"]
                start, end = withdraw["points"]
                self.assertEqual(approach["points"][-1], parked)
                # ABC enter directly. D turns near slot 3, then enters straight.
                planned_entry = parked[1] - approach["points"][-2][1]
                if rack == "D":
                    self.assertGreater(planned_entry, 0.)
                    self.assertEqual(approach["points"][-2][0], parked[0])
                else:
                    self.assertGreater(planned_entry, .26)
                final_move = next(row for row in reversed(self.events[:i])
                                  if row["event"] == "move_sent")
                self.assertTrue(final_move["carrying"])
                self.assertGreater(final_move["target_forward_m"], 0.)
                self.assertTrue(approach["carrying"])
                self.assertEqual(start, parked)
                self.assertEqual(start[0], end[0])
                reverse_target = {"B": 2.75-1.2058, "D": .55}.get(rack, .34)
                self.assertAlmostEqual(start[1] - end[1], reverse_target)
                self.assertEqual(following["points"][0], end)

                commands = (row for row in self.events[i+1:] if row["event"] == "move_sent")
                first = next(commands)
                if rack == "B":
                    c_view = next(row["waypoints"][-1] for row in self.events[i+1:]
                                  if row["event"] == "path" and row["rack"] == "C" and not row["carrying"])
                    x, y, yaw = release["pose"]
                    reverse_target = -rack_mission.rotated(c_view[0]-x, c_view[1]-y, -yaw)[0]
                self.assertFalse(first["carrying"])
                self.assertEqual((first["target_left_m"], first["dyaw_rad"]), (0., 0.))
                self.assertAlmostEqual(first["target_forward_m"], -reverse_target, places=4)
                self.assertAlmostEqual(first["dx_m"], -reverse_target * self.cfg["robot"]["translation_scale_x"], places=4)
                reverse = -first["target_forward_m"]
                for maneuver in commands:
                    if maneuver["target_left_m"] or maneuver["dyaw_rad"]:
                        break
                    self.assertLess(maneuver["target_forward_m"], 0.)
                    reverse -= maneuver["target_forward_m"]
                else:
                    self.fail("Missing a lateral move or turn after release")
                self.assertAlmostEqual(reverse, reverse_target, places=4)
                if rack == "B":
                    self.assertLess(abs(maneuver["target_forward_m"]), .005)
                    self.assertLess(maneuver["target_left_m"], -.35)
                if rack == "D":
                    self.assertAlmostEqual(maneuver["target_left_m"], 0.235)
                    self.assertAlmostEqual(next(commands)["dyaw_rad"], math.radians(45))

    def test_c_loaded_final_command_is_longitudinal_despite_lane_and_heading_error(self):
        cfg = rack_mission.load_config(WORKSPACE/"field.json")
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        for yaw, side in ((1., .005), (-1., -.005), (1.7, -.020), (-1.7, .020)):
            with self.subTest(yaw=yaw, side=side):
                robot = rack_mission.SimRobot(cfg, Mock())
                mission = rack_mission.Mission(cfg, field, robot, None, Mock())
                robot.odom[:] = robot.actual[:] = (1.70, .72+side, math.radians(yaw))
                robot.carrying = True
                del mission.obstacles["C"]
                for key in "AB":
                    mission.obstacles[key] = field.dropped_obstacle(key, "AB".index(key))
                with patch.object(robot, "move", wraps=robot.move) as move:
                    mission.move_to(field.drop(3), transit=True, straight_finish=True)
                translations = [call.args for call in move.call_args_list if not call.args[2]]
                advance, = [(dx,dy) for dx,dy,_ in translations if abs(dx) > 1e-6]
                self.assertGreater(advance[0], .70)
                self.assertEqual(advance[1], 0.)
                self.assertLessEqual(math.dist(robot.pose()[:2], field.drop(3)[:2]), .020)

    def test_c_uses_first_strafe_to_compensate_heading_and_stopping_error(self):
        cfg = rack_mission.load_config(WORKSPACE/"field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        robot = rack_mission.SimRobot(cfg, Mock())
        mission = rack_mission.Mission(cfg, field, robot, None, Mock())
        robot.actual[:] = robot.odom[:] = (1.70, .315, math.radians(-.7))
        robot.carrying = True
        del mission.obstacles["C"]
        for index, key in enumerate("AB"):
            mission.obstacles[key] = field.dropped_obstacle(key, index)
        move = robot.move

        def with_measured_error(forward, left, turn, **kw):
            if left > .30:
                move(forward, left-.006, turn, **kw)
                robot.actual[2] = robot.odom[2] = math.radians(-1.2)
            else:
                move(forward, left, turn, **kw)

        with patch.object(robot, "move", side_effect=with_measured_error) as commands:
            mission.navigate(field.drop(3), rack="C")
        strafe, advance = [cmd.args for cmd in commands.call_args_list]
        self.assertGreater(strafe[1], .405)
        self.assertGreater(advance[0], .70)
        self.assertEqual(advance[1:], (0., 0.))
        self.assertLess(math.dist(robot.pose()[:2], field.drop(3)[:2]), .020)

    def test_b_to_c_extended_reverse_falls_back_when_the_aisle_is_blocked(self):
        field = rack_mission.Field(self.cfg["field"], self.cfg["robot"])
        obstacles = dict(field.racks)
        for index, key in enumerate("AB"):
            obstacles[key] = field.dropped_obstacle(key, index)
        # Actual B release heading and position on the 181.175 s run.
        released = (2.747, .725, math.radians(-.3))
        view = (1.2058, .315, 0.)
        reverse = rack_mission.c_approach_withdrawal(field, released, view, obstacles)
        self.assertGreater(reverse, 1.50)
        bend = rack_mission._field_shift(released, -reverse)
        self.assertTrue(field.segment_clear(bend, view, obstacles, extra_m=.05))
        for blocked in ((1.85, .73), (1.22, .51)):
            with self.subTest(blocked=blocked):
                obstacles["D"] = blocked
                self.assertTrue(field.withdrawal_clear(
                    released, rack_mission._field_shift(released, -field.drop_withdrawal), obstacles, "B"))
                self.assertIsNone(rack_mission.c_approach_withdrawal(field, released, view, obstacles))

    def test_simulated_translation_gains_can_be_tuned_separately(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        cfg["robot"].update(translation_scale_x=1.5, translation_scale_y=1.)
        cfg["field"]["start_pose"] = (0., 0., 0.)
        for forward, left, wheel_x, wheel_y in ((-0.20, 0., -0.30, 0.), (0., 0.10, 0., 0.10)):
            with self.subTest(forward=forward, left=left):
                log = Mock()
                robot = rack_mission.SimRobot(cfg, log)
                robot.move(forward, left, 0.)
                move, = [call.kwargs for call in log.call_args_list if call.args == ("move_sent",)]
                self.assertAlmostEqual(move["dx_m"], wheel_x)
                self.assertAlmostEqual(move["dy_m"], wheel_y)
                self.assertEqual(robot.pose()[:2], (forward, left))

    def test_withdraw_from_a_at_release_heading(self):
        for blocked in (False, True):
            with self.subTest(blocked=blocked):
                cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
                field = rack_mission.Field(cfg["field"], cfg["robot"])
                cfg["field"]["start_pose"] = field.drop_approach(0)
                robot = rack_mission.SimRobot(cfg, Mock())
                robot.carrying = True
                release = []

                def log(event, **details):
                    if event == "stage" and details["stage"] == "放下":
                        robot.actual[2] = math.radians(3)
                    if event == "stage" and details["stage"] == "退叉":
                        release.append(robot.pose())
                        move.reset_mock()
                        if blocked:
                            x, y, yaw = robot.pose()
                            dx, dy = rack_mission.rotated(-0.33, 0., yaw)
                            mission.obstacles["B"] = (x+dx, y+dy, yaw)

                mission = rack_mission.Mission(cfg, field, robot, None, log)
                del mission.obstacles["A"]
                with patch.object(robot, "move", wraps=robot.move) as move:
                    if blocked:
                        with self.assertRaises(RuntimeError):
                            mission.deliver("A", 0)
                        self.assertTrue(release)
                        move.assert_not_called()
                        continue
                    mission.deliver("A", 0)
                x, y, yaw = release[0]
                self.assertFalse(field.turn_clear((x,y,yaw), field.drop_yaw, mission.obstacles))
                dx, dy, turn = move.call_args_list[0].args
                self.assertAlmostEqual(dx, -field.drop_withdrawal)
                self.assertEqual((dy, turn), (0., 0.))
                wx, wy = rack_mission.rotated(dx, dy, yaw)
                end = x + wx, y + wy
                self.assertTrue(field.segment_clear(end, end, mission.obstacles, yaw=yaw))

    def test_operator_can_confirm_withdrawal_without_repeating_release(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        cfg["field"]["start_pose"] = field.drop_approach(0)
        robot = rack_mission.SimRobot(cfg, Mock())
        robot.carrying = True
        mission = rack_mission.Mission(cfg, field, robot, None, Mock(), prompt_offset=True)
        del mission.obstacles["A"]

        def confirm(parked):
            self.assertFalse(parked.carrying)
            self.assertEqual(mission.delivered, ["A"])
            move.reset_mock()
            return "c"

        with (patch.object(field, "withdrawal_clear", return_value=False),
              patch.object(robot, "move", wraps=robot.move) as move,
              patch.object(robot, "servo", wraps=robot.servo) as servo,
              patch.object(rack_mission, "read_offset_line", side_effect=confirm) as reader,
              contextlib.redirect_stdout(io.StringIO())):
            mission.deliver("A", 0)
        reader.assert_called_once_with(robot)
        servo.assert_called_once_with(False)
        move.assert_called_once_with(-field.drop_withdrawal, 0., 0., precision=False, verify_heading=False, withdrawal=True)

    def test_real_preflight_accepts_stock_pixel_configuration(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        self.assertTrue(all(value is None for value in cfg["vision"]["mount"].values()))
        self.assertIsNone(cfg["vision"]["intrinsics"])
        rack_mission.validate_task(cfg, "ABCD", simulate=False)

    def test_rack_map_tolerance_and_qr_timeout_migrate_once(self):
        with tempfile.TemporaryDirectory() as root:
            field = Path(root) / "field.json"
            for old, expected in (
                ({"max_map_correction_m": .16, "qr_timeout_s": 4.}, (.16, .25, 6.)),
                ({"max_map_correction_m": .13, "qr_timeout_s": 5.}, (.13, .13, 5.)),
                ({"max_map_correction_m": .13, "rack_relocalization_tolerance_m": .22,
                  "qr_timeout_s": 4.}, (.13, .22, 4.)),
            ):
                with self.subTest(old=old):
                    field.write_text(json.dumps({"task": old}))
                    cfg = rack_mission.load_config(field)
                    actual = cfg["task"]
                    self.assertEqual((actual["max_map_correction_m"], actual["rack_relocalization_tolerance_m"],
                                      actual["qr_timeout_s"]), expected)
                    field.write_text(json.dumps(cfg))
                    self.assertEqual(rack_mission.load_config(field)["task"], actual)

    def test_rack_pose_fix_accepts_last_d_rack_offset_and_prompts_for_larger_offset(self):
        from rack_qr_scan import _fix_rack_pose
        task = rack_mission.load_config(WORKSPACE / "field.json")["task"]
        mission = Mock(task=task, shift=[0., 0.])
        pose = (1., 1., math.pi)
        # The measured D correction was +21.8 cm along the field and +4.2 cm across it.
        _fix_rack_pose(mission, "D", "RACKD_VI32", pose, pose, (.218, .042))
        mission.confirm_override.assert_not_called()
        self.assertAlmostEqual(mission.shift[0], .218)
        self.assertAlmostEqual(mission.shift[1], .042)
        mission.confirm_override.side_effect = RuntimeError("declined")
        with self.assertRaisesRegex(RuntimeError, "declined"):
            _fix_rack_pose(mission, "D", "RACKD_VI32", pose, pose, (.26, 0.))
        self.assertAlmostEqual(mission.shift[0], .218)

    def test_insertion_error_waits_for_operator_before_lift(self):
        cases = ((0.031, 0., None), (0., 0.024, None), (0.031, 0., "c"),
                 (0.031, 0., "q"), (0., 0.024, ""))
        for short, right, answer in cases:
            with self.subTest(short=short, right=right, answer=answer):
                cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
                field = rack_mission.Field(cfg["field"], cfg["robot"])
                scan = rack_mission.select_rack_scan_pose(cfg, field, "A", field.racks)
                cfg["field"]["start_pose"] = scan
                log = Mock()
                robot = rack_mission.SimRobot(cfg, log)
                vision = rack_mission.SimVision(field, cfg, robot, log)
                vision.range_model = qr_distance.load_model(WORKSPACE / qr_distance.DEFAULT_MODEL)
                mission = rack_mission.Mission(cfg, field, robot, vision, log, prompt_offset=answer is not None)
                move = robot.move

                def move_with_error(dx, dy, dyaw, **options):
                    if options.get("docking"):
                        yaw = robot.pose()[2]
                        move(dx - short, dy, dyaw, **options)
                        wx, wy = rack_mission.rotated(0., -right, yaw)
                        robot.odom[0] += wx
                        robot.odom[1] += wy
                    else:
                        move(dx, dy, dyaw, **options)

                # The first blank line is the normal manual strafe prompt at A.
                answers = [] if answer is None else ["", answer]
                with (patch.object(robot, "move", side_effect=move_with_error) as movement,
                      patch.object(robot, "servo") as servo,
                      patch.object(rack_mission, "read_offset_line", side_effect=answers) as terminal,
                      contextlib.redirect_stdout(io.StringIO())):
                    if answer == "c":
                        mission.pickup("A")
                        servo.assert_called_once_with(True)
                        self.assertNotIn("A", mission.obstacles)
                    else:
                        with self.assertRaises(RuntimeError):
                            mission.pickup("A")
                        servo.assert_not_called()
                        self.assertIn("A", mission.obstacles)
                self.assertEqual(terminal.call_count, len(answers))
                self.assertEqual(sum(bool(c.kwargs.get("docking")) for c in movement.call_args_list), 1)
                event, = [call.kwargs for call in log.call_args_list if call.args == ("fork_travel",)]
                self.assertAlmostEqual(event["requested_forward_m"] - event["actual_forward_m"], short)
                self.assertAlmostEqual(event["actual_right_m"], right)
                self.assertAlmostEqual(event["endpoint_error_m"], math.hypot(short, right))
                if answer is not None:
                    decision, = [call.kwargs for call in log.call_args_list if call.args == ("operator_decision",)]
                    self.assertEqual(decision["decision"], "continue" if answer == "c" else "abort")
                    self.assertIn("终点误差", decision["reason"])
                    self.assertIn("举升", decision["action"])
                    self.assertEqual(decision["stage"], "直线进叉")

    def test_pickup_checks_stopped_dock_timeout_before_lifting(self):
        for short, interactive, fault, lifts in (
            (.009, False, False, True),
            (.030, False, False, False),
            (.030, True, False, True),
            (.009, True, True, False),
        ):
            with self.subTest(short=short, interactive=interactive, fault=fault):
                cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
                field = rack_mission.Field(cfg["field"], cfg["robot"])
                cfg["field"]["start_pose"] = rack_mission.select_rack_scan_pose(cfg, field, "A", field.racks)
                log = Mock()
                robot = rack_mission.SimRobot(cfg, log)
                vision = rack_mission.SimVision(field, cfg, robot, log)
                vision.range_model = qr_distance.load_model(WORKSPACE / qr_distance.DEFAULT_MODEL)
                mission = rack_mission.Mission(cfg, field, robot, vision, log, prompt_offset=interactive)
                simulate_move = robot.move

                def report_endpoint(dx, dy, dyaw, **options):
                    if not options.get("docking"):
                        return simulate_move(dx, dy, dyaw, **options)
                    simulate_move(dx - short, dy, dyaw, **options)
                    if fault:
                        raise RuntimeError("ESP32 动作 21 故障")
                    raise rack_mission.StoppedTranslationTimeout("ESP32 动作 21 执行超时", 21, short, 0.)

                answers = [""] if interactive else []  # Skip the routine pre-scan strafe.
                if interactive and not fault:
                    answers.append("c")
                with (patch.object(robot, "move", side_effect=report_endpoint) as movement,
                      patch.object(rack_mission, "read_offset_line", side_effect=answers) as terminal,
                      contextlib.redirect_stdout(io.StringIO())):
                    if lifts:
                        mission.pickup("A")
                    else:
                        with self.assertRaisesRegex(RuntimeError, "动作 21 故障" if fault else "终点误差"):
                            mission.pickup("A")
                self.assertEqual(robot.carrying, lifts)
                self.assertEqual("A" in mission.obstacles, not lifts)
                self.assertEqual(terminal.call_count, len(answers))
                self.assertEqual(sum(bool(c.kwargs.get("docking")) for c in movement.call_args_list), 1)
                accepted = [c.kwargs for c in log.call_args_list if c.args == ("translation_timeout_accepted",)]
                if lifts:
                    self.assertEqual(len(accepted), 1)
                    self.assertEqual(accepted[0]["operator_confirmed"], interactive)
                    self.assertAlmostEqual(accepted[0]["position_error_m"], short)
                else:
                    self.assertEqual(accepted, [])

    def test_b_pickup_with_code_just_beyond_the_far_ruler_mark(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        rack_mission.select_rack_scan_pose(cfg, field, "B", field.racks)
        x, y, yaw = field.pickup("B")
        cfg["field"]["start_pose"] = (x-0.55, y+0.035, yaw)
        robot = rack_mission.SimRobot(cfg, Mock())
        vision = Mock()
        vision.range_model = qr_distance.load_model(WORKSPACE / qr_distance.DEFAULT_MODEL)
        # The field report gave the width; the 149 px height is a test fixture.
        sample = dict(text="RACKB_KM3J", width=1280, height=720, frame_id="camera",
                      corners=[(562, 280), (718, 280), (718, 429), (562, 429)])
        vision.observe.return_value = sample
        log = Mock()
        mission = rack_mission.Mission(cfg, field, robot, vision, log)
        with patch.object(mission, "navigate"), contextlib.redirect_stdout(io.StringIO()):
            mission.pickup("B")
        vision.observe.assert_called_once_with("RACKB", timeout=cfg["task"]["qr_timeout_s"], metric=False)
        self.assertAlmostEqual(sample["rack_alignment"]["vehicle_gap_cm"], 33.66769, places=4)
        self.assertTrue(sample["rack_alignment"]["extrapolated"])
        travel, = [c.kwargs for c in log.call_args_list if c.args == ("fork_travel",)]
        self.assertAlmostEqual(travel["requested_forward_m"], (49 + 33.66769 - 28.08 + 1)/100, places=5)
        self.assertTrue(robot.carrying)

    def test_b_scan_accepts_and_labels_a_65_cm_estimate(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        x, y, yaw = field.pickup("B")
        cfg["field"]["start_pose"] = (x-0.8592, y+0.035, yaw)
        robot = rack_mission.SimRobot(cfg, Mock())
        vision = Mock()
        vision.range_model = qr_distance.load_model(WORKSPACE / qr_distance.DEFAULT_MODEL)
        # Synthetic corner spans from the deployed model at the 65 cm limit.
        width, height = 82.827015607, 76.484267226
        sample = dict(text="RACKB_KM3J", width=1280, height=720, frame_id="camera",
                      corners=[(640 + dx*width/2, 360 + dy*height/2)
                               for dx, dy in ((-1,-1), (1,-1), (1,1), (-1,1))])
        vision.observe.return_value = sample
        with tempfile.TemporaryDirectory() as output, contextlib.redirect_stdout(io.StringIO()) as console:
            log = rack_mission.RunLog(Path(output))
            with log.stream:
                mission = rack_mission.Mission(cfg, field, robot, vision, log)
                remaining = rack_mission.scan_and_approach(mission, "B", scan_only=True)
        self.assertAlmostEqual(sample["rack_alignment"]["vehicle_gap_cm"], 65)
        self.assertTrue(sample["rack_alignment"]["extrapolated"])
        self.assertIn("65.0 cm（外推估距）", console.getvalue())
        self.assertAlmostEqual(remaining, 0.8592)
        self.assertFalse(robot.carrying)

    def test_missing_qr_after_strafe_retries_only_the_observation(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        rack_mission.select_rack_scan_pose(cfg, field, "A", field.racks)
        x, y, yaw = field.pickup("A")
        cfg["field"]["start_pose"] = (x-0.493, y+cfg["task"]["pixel_dock"]["right_m"]+0.022, yaw)
        log = Mock()
        robot = rack_mission.SimRobot(cfg, log)
        vision = rack_mission.SimVision(field, cfg, robot, log)
        vision.range_model = qr_distance.load_model(WORKSPACE / qr_distance.DEFAULT_MODEL)
        mission = rack_mission.Mission(cfg, field, robot, vision, log, prompt_offset=True)
        observe = vision.observe
        moves_at_observation = []
        def temporary_loss(expected, **options):
            moves_at_observation.append(move.call_count)
            if len(moves_at_observation) == 2:
                raise rack_mission.VisionTimeout("未读到已锁定的码")
            return observe(expected, **options)

        # A blind continue cannot substitute for a missing measurement.
        answers = iter(("", "c", "r"))
        def respond(parked):
            answer = next(answers)
            if answer == "r":
                parked.wait(40.)
            return answer

        with (patch.object(mission, "navigate"), patch.object(robot, "move", wraps=robot.move) as move,
              patch.object(vision, "observe", side_effect=temporary_loss),
              patch.object(rack_mission, "read_offset_line", side_effect=respond) as terminal,
              contextlib.redirect_stdout(io.StringIO())):
            mission.pickup("A")
        self.assertEqual(moves_at_observation, [0, 1, 1])
        self.assertEqual(terminal.call_count, 3)
        self.assertTrue(robot.carrying)
        self.assertEqual(sum(bool(c.kwargs.get("docking")) for c in move.call_args_list), 1)
        decision, = [call.kwargs for call in log.call_args_list if call.args == ("operator_decision",)]
        self.assertEqual(decision["decision"], "retry")
        self.assertIn("未读到", decision["reason"])

    def test_parked_station_accepts_only_its_qr_text_on_any_backing(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest("Camera frame fixture requires NumPy")
        for config, trace, metric in ((WORKSPACE / "field.json", self.events, False),
                                      (self.metric_config, self.metric_events, True)):
            cfg = rack_mission.load_config(config, no_lidar=True)
            field = rack_mission.Field(cfg["field"], cfg["robot"])
            for name, other in (("START", "END"), ("END", "START")):
                reference, = [e for e in trace if e["event"] == "simulated_qr" and e["text"] == name]
                view = tuple(reference["station_check"]["pose"])
                # Replay the decoded QR geometry through the live-camera branch.
                observation = {k: v for k, v in reference.items()
                               if k not in ("event", "simulated", "station_check", "t_s")}
                mission = rack_mission.Mission(cfg, field, Mock(), Mock(), Mock())
                mission.obstacles = {}
                mission.pose = lambda: view
                for backing in ((0, 190, 0), (150, 150, 150)):
                    frame = np.full((observation["height"], observation["width"], 3), backing, dtype=np.uint8)
                    for text in (name, other):
                        with self.subTest(metric=metric, station=name, text=text, backing=backing):
                            mission.vision.observe.reset_mock()
                            mission.log.reset_mock()
                            mission.vision.observe.return_value = dict(observation, text=text, _image=frame)
                            if text == name:
                                sample = rack_mission.observe_station(mission, name, view)
                                self.assertEqual(sample["text"], name)
                                self.assertNotIn("color", sample["station_check"])
                                self.assertEqual(mission.log.call_args.args, ("station_verified",))
                            else:
                                with self.assertRaisesRegex(RuntimeError, "码文不符"):
                                    rack_mission.observe_station(mission, name, view)
                                self.assertNotIn("station_verified", [c.args[0] for c in mission.log.call_args_list])
                            mission.vision.observe.assert_called_once_with(
                                name, timeout=cfg["task"]["qr_timeout_s"], metric=metric)
                mission.pose = lambda: (view[0], view[1], view[2] + math.pi)
                mission.vision.observe.reset_mock()
                with self.subTest(metric=metric, station=name, pose="wrong heading"):
                    with self.assertRaisesRegex(RuntimeError, "未到达"):
                        rack_mission.observe_station(mission, name, view)
                    mission.vision.observe.assert_not_called()

    def test_parked_qr_uses_the_actual_code_for_station_confirmation(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        post, _, view = rack_mission.station_geometry(cfg, field, "START")
        cfg["stations"]["START"]["range_max_m"] = math.dist(view[:2], post[:2]) + 0.001
        # A 2 cm parking offset is within the observation tolerance, but puts
        # the mapped post just outside that planning range.
        pose = (view[0]-0.02, view[1], view[2])
        vision = Mock()
        vision.observe.return_value = dict(text="START", width=100, height=100,
                                           corners=[[20,20], [80,20], [80,80], [20,80]])
        mission = rack_mission.Mission(cfg, field, Mock(), vision, Mock())
        mission.pose = lambda: pose
        sample = rack_mission.observe_station(mission, "START", view)
        self.assertGreater(sample["station_check"]["map_post_distance_m"], cfg["stations"]["START"]["range_max_m"])
        self.assertEqual(sample["text"], "START")

    def test_center_then_compensate_before_each_lift(self):
        reference = self.cfg["task"]["pixel_dock"]
        self.assertEqual(reference["right_m"], 0.035)
        for key in "ABCD":
            with self.subTest(rack=key):
                start = next(i for i, e in enumerate(self.events)
                             if e.get("stage") == "扫码对接" and e.get("rack") == key)
                lift = next(i for i, e in enumerate(self.events)
                            if e.get("stage") == "举升" and e.get("rack") == key)
                docking = self.events[start:lift]
                scans = [(i, e) for i, e in enumerate(docking) if e["event"] == "simulated_qr"]
                (scan_index, sample), = scans
                self.assertEqual(sample["text"], f"RACK{key}_SIM1")
                self.assertNotIn("camera_xyz_m", sample)
                x_fraction = sum(p[0] for p in sample["corners"]) / (4*sample["width"])
                self.assertAlmostEqual(x_fraction, 0.5, delta=self.cfg["vision"]["rack_target_x_tolerance"])
                gap = sample["rack_alignment"]["vehicle_gap_cm"]
                self.assertGreaterEqual(gap, 23)
                self.assertLessEqual(gap, 33)
                before = next(e for e in reversed(self.events[:start+scan_index]) if e["event"] == "odometry")
                rack_x, rack_y = self.cfg["field"]["rack_centers_m"][key]
                yaw = self.cfg["field"]["entry_yaw_rad"][key]
                x, y, _ = before["true_pose"]
                forward, _ = rack_mission.rotated(rack_x-x, rack_y-y, -yaw)
                expected_gap = forward - reference["remaining_m"] + reference["gap_m"]
                self.assertAlmostEqual(gap / 100, expected_gap, delta=0.004)
                centered, = [e for e in docking[:scan_index] if e["event"] == "camera_centered"]
                self.assertTrue(centered["within_image_tolerance"])
                self.assertLess(centered["corrections"], 5)

                # In the physical trajectory after the centred observation there must
                # be exactly one sideways motion. The simulator slips 1.2% per move.
                lateral_moves = []
                after = [e for e in docking[scan_index+1:] if e["event"] == "odometry"]
                for e in after:
                    x, y, yaw = before["true_pose"]
                    xx, yy, _ = e["true_pose"]
                    forward = (xx-x)*math.cos(yaw) + (yy-y)*math.sin(yaw)
                    left = -(xx-x)*math.sin(yaw) + (yy-y)*math.cos(yaw)
                    if abs(left) > 0.0001:
                        self.assertAlmostEqual(forward, 0, places=5)
                        lateral_moves.append(left)
                    before = e
                self.assertEqual(len(lateral_moves), 1)
                self.assertAlmostEqual(lateral_moves[0], -0.035*0.988, places=5)
                extra = self.cfg["task"]["fork_extra_m"]
                self.assertEqual(extra, 0.01)
                entry = self.cfg["field"]["entry_yaw_rad"][key]
                lift = (rack_x + extra*math.cos(entry), rack_y + extra*math.sin(entry))
                self.assertLess(math.dist(after[-1]["true_pose"][:2], lift), 0.012)
                ready, = [e for e in docking if e["event"] == "fork_line_ready"]
                travel, = [e for e in docking if e["event"] == "fork_travel"]
                self.assertAlmostEqual(travel["requested_forward_m"] + ready["advanced_m"],
                                       reference["remaining_m"] + gap / 100 - reference["gap_m"] + extra)
                commands = [e for e in docking[scan_index+1:] if e["event"] == "move_sent"]
                right_shift, = [e for e in commands if e["dy_m"]]
                insertion, = [e for e in commands if e["docking"] and e["dx_m"] > 0]
                self.assertAlmostEqual(right_shift["dy_m"], -0.0385)
                self.assertAlmostEqual(insertion["dx_m"], travel["requested_forward_m"] * 1.05)

    def test_five_slow_corrections_allow_small_residual(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        scan = rack_mission.select_rack_scan_pose(cfg, field, "A", field.racks)
        cfg["field"]["start_pose"] = scan
        events = []
        def log(event, **fields):
            events.append(dict(event=event, **fields))
        robot = rack_mission.SimRobot(cfg, log)
        vision = rack_mission.SimVision(field, cfg, robot, log)
        vision.range_model = qr_distance.load_model(WORKSPACE / qr_distance.DEFAULT_MODEL)
        mission = rack_mission.Mission(cfg, field, robot, vision, log)
        move = robot.move
        left_commands = []

        def partial_strafe(dx, dy, yaw, **options):
            if dy > 0:
                self.assertTrue(options["precision"])
                left_commands.append(dy)
                dy *= 0.12 if len(left_commands) < 5 else 0.75
            move(dx, dy, yaw, **options)

        with patch.object(robot, "move", side_effect=partial_strafe):
            remaining = rack_mission.scan_and_approach(mission, "A")
        centered, = [e for e in events if e["event"] == "camera_centered"]
        self.assertEqual(len(left_commands), 5)
        self.assertEqual(centered["corrections"], 5)
        self.assertLessEqual(abs(centered["residual_left_m"]), cfg["task"]["dock_tolerance_m"])
        self.assertGreater(remaining, 0)
        self.assertEqual(sum(e["event"] == "fork_line_ready" for e in events), 1)

    def test_qr_pickup_travel_and_heading_after_short_strafe(self):
        # Simulate the same lateral stopping error at every rack. At C/D also
        # check which heading (and which position) the next fork command uses.
        cases = [("A", -2., 0.), ("B", -2., 0.), ("C", -2., 2.), ("C", -1.7, 0.),
                 ("D", 0., 0.), ("D", 2., -2.), ("D", -3.5, 3.5)]
        for key, slip_deg, correction_deg in cases:
            with self.subTest(rack=key, yaw_after_strafe_deg=slip_deg):
                cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
                field = rack_mission.Field(cfg["field"], cfg["robot"])
                waiting = {k: field.racks[k] for k in "ABCD"["ABCD".index(key):]}
                rack_mission.select_rack_scan_pose(cfg, field, key, waiting)
                rack_x, rack_y, rack_yaw = field.pickup(key)
                yaw = field.pickup_yaw(key)
                reference = cfg["task"]["pixel_dock"]
                right = reference["right_m"]
                # Park 49.3 cm before the lift, with the tag 7.5 mm right of the camera axis.
                tag_from_lift = field.empty_half[0] + reference["gap_m"] - reference["remaining_m"]
                tag_left = tag_from_lift * math.sin(rack_yaw - yaw)
                dx, dy = rack_mission.rotated(-0.493, tag_left + right + 0.0075, yaw)
                cfg["field"]["start_pose"] = (rack_x + dx, rack_y + dy, yaw)
                log = Mock()
                robot = rack_mission.SimRobot(cfg, log)
                vision = rack_mission.SimVision(field, cfg, robot, log)
                vision.range_model = qr_distance.load_model(WORKSPACE / qr_distance.DEFAULT_MODEL)
                mission = rack_mission.Mission(cfg, field, robot, vision, log)
                mission.obstacles = waiting
                move = robot.move
                commands = []
                positions = {}

                def short_move(dx, dy, turn, **options):
                    right_shift = math.isclose(dy, -right)
                    if options.get("docking"):
                        commands.append(("insert", dx))
                        positions["insert"] = robot.pose()
                    elif dy:
                        commands.append(("strafe", dy))
                        if abs(dy) <= 0.008:
                            return
                        if right_shift:
                            dy += 0.007
                    elif dx > 0:
                        dx -= 0.006
                        commands.append(("advance", dx))
                    elif turn:
                        self.assertEqual((dx, dy), (0., 0.))
                        commands.append(("turn", math.degrees(turn)))
                    receipt = move(dx, dy, turn, **options)
                    if right_shift:
                        self.assertEqual(bool(options.get("verify_heading")), key in "CD")
                        # The -3.5° D case crosses the signed IMU boundary to +179.5°.
                        robot.actual[2] = math.remainder(yaw + math.radians(slip_deg), math.tau)
                        positions["after_strafe"] = robot.pose()
                    return receipt

                # Drive the normal pickup sequence starting at the rack scan position.
                with (patch.object(mission, "navigate"), patch.object(rack_mission, "d_turnaround_pose", return_value=None),
                      patch.object(robot, "move", side_effect=short_move)):
                    mission.pickup(key)
                self.assertTrue(robot.carrying)
                expected = ["strafe", "turn", "insert"] if correction_deg else ["strafe", "insert"]
                self.assertEqual([kind for kind, _ in commands], expected)
                self.assertAlmostEqual(commands[0][1], -right)
                if correction_deg:
                    self.assertAlmostEqual(commands[1][1], correction_deg)
                self.assertEqual(positions["after_strafe"][:2], positions["insert"][:2])
                insertion_yaw_error = rack_mission.wrap(positions["insert"][2]-yaw)
                self.assertAlmostEqual(math.degrees(insertion_yaw_error), slip_deg + correction_deg)
                seen, = [c.kwargs for c in log.call_args_list if c.args == ("simulated_qr",)]
                gap = seen["rack_alignment"]["vehicle_gap_cm"] / 100
                total = reference["remaining_m"] + gap - reference["gap_m"] + cfg["task"]["fork_extra_m"]
                if key == "A":
                    self.assertGreater(total, 0.45)
                travelled = sum(value for kind, value in commands if kind in ("advance", "insert"))
                self.assertAlmostEqual(travelled, total, places=4)
                centered, = [c.kwargs for c in log.call_args_list if c.args == ("camera_centered",)]
                self.assertEqual(centered["corrections"], 0)
                self.assertFalse(centered["within_image_tolerance"])
                self.assertAlmostEqual(centered["residual_left_m"], -0.0075, delta=0.0001)

    def test_metric_camera_observations(self):
        observed = []
        pose = self.cfg["field"]["start_pose"]
        for sample in self.metric_events:
            if sample["event"] == "odometry":
                pose = sample["true_pose"]
            if sample["event"] != "simulated_qr" or "rack_alignment" not in sample:
                continue
            key = sample["text"].split("_")[0].removeprefix("RACK")
            observed.append(key)
            with self.subTest(rack=key):
                alignment = sample["rack_alignment"]
                # Independently measure the visible gap from the simulator's physical
                # pose, including the leading bumper corner during the D scan turn.
                rack_x = self.cfg["field"]["rack_centers_m"][key][0]
                entry = self.cfg["field"]["entry_yaw_rad"][key]
                extent = 0.115*(abs(math.cos(pose[2])) + abs(math.sin(pose[2])))
                gap = (rack_x-pose[0])*math.cos(entry) - 0.075 - extent
                self.assertAlmostEqual(alignment["front_gap_m"], gap, places=5)
                self.assertAlmostEqual(alignment["lens_range_m"], math.hypot(*sample["camera_xyz_m"]))
                self.assertAlmostEqual(alignment["lens_range_m"], 0.28, delta=0.05)
                self.assertAlmostEqual(alignment["front_gap_m"], 0.28, delta=0.05)
                self.assertAlmostEqual(sample["qr_center_x_fraction"], 0.45, delta=0.025)
        self.assertEqual(observed, list("ABCD"))

    def test_displayed_scan_stops(self):
        legs = [leg for leg in self.route["legs"] if leg.get("action") == "scan" and leg["rack"]]
        self.assertEqual([leg["rack"] for leg in legs], list("ABCD"))
        for leg in legs:
            with self.subTest(rack=leg["rack"]):
                scan = leg["scan"]
                entry = self.cfg["field"]["entry_yaw_rad"][leg["rack"]]
                signed_gap = (scan["rack_edge_xy"][1] - scan["bumper_xy"][1]) * math.cos(entry)
                self.assertAlmostEqual(signed_gap, scan["front_gap_m"], places=5)
                self.assertAlmostEqual(scan["front_gap_m"], 0.28, delta=0.05)
                self.assertAlmostEqual(scan["lens_range_m"], 0.28, delta=0.05)
                self.assertLessEqual(math.dist(scan["lens_xy"], scan["qr_xy"]), scan["lens_range_m"] + 1e-7)

    def test_d_moves_and_turns_to_scan_then_reverses_under_load(self):
        for trace in (self.events, self.metric_events):
            turns = [i for i, e in enumerate(trace) if e["event"] == "move_sent"
                     and abs(e["dyaw_rad"]) > math.radians(170)]
            self.assertEqual(len(turns), 2)
            empty, loaded = (trace[i] for i in turns)
            self.assertFalse(empty["carrying"])
            self.assertTrue(loaded["carrying"])
            self.assertAlmostEqual(math.degrees(empty["dyaw_rad"]), -177., delta=1.8)
            self.assertGreater(math.hypot(empty["target_forward_m"], empty["target_left_m"]), 0.1)
            self.assertAlmostEqual(empty["max_angular_rad_s"], math.radians(rack_mission.DEFAULT_ROBOT["turnaround_deg_s"]))
            self.assertLess(loaded["target_forward_m"], -.3)
            self.assertGreater(loaded["target_left_m"], .3)
            self.assertAlmostEqual(loaded["max_linear_mps"], self.cfg["robot"]["loaded_turn_mps"])
            self.assertAlmostEqual(loaded["max_angular_rad_s"], math.radians(self.cfg["robot"]["angular_deg_s"]))
            scan = next(i for i, e in enumerate(trace) if e["event"] == "simulated_qr"
                        and e["text"].startswith("RACKD_"))
            self.assertLess(turns[0], scan)
            scan_start = next(i for i in range(turns[0]+1, scan) if trace[i]["event"] == "stage"
                              and trace[i]["stage"] == "扫码对接")
            empty_moves = [e for e in trace[turns[0]+1:scan_start] if e["event"] == "move_sent"]
            self.assertFalse(empty_moves, empty_moves)
            heading, = [e for e in trace[turns[0]:scan] if e["event"] == "turnaround_heading"]
            self.assertAlmostEqual(math.remainder(heading["target_deg"], 360.), -177.)
            self.assertLess(abs(heading["residual_deg"]), self.cfg["task"]["axis_deadband_deg"])
            lift = next(i for i in range(scan, turns[1]) if trace[i].get("stage") == "举升")
            if trace is self.events:
                check, = [e for e in trace[scan:lift] if e["event"] == "pre_fork_heading"]
                self.assertAlmostEqual(math.remainder(check["target_deg"], 360.), -177.)
            first_loaded = next(e for e in trace[lift:] if e["event"] == "move_sent")
            self.assertIs(first_loaded, loaded)
            placed = next(i for i in range(turns[1], len(trace)) if trace[i]["event"] == "delivered")
            approach = trace[turns[1]+1:placed]
            heading, = [e for e in approach if e["event"] == "turnaround_heading" and e["carrying"]]
            self.assertAlmostEqual(heading["target_deg"], 0.)
            self.assertLess(abs(heading["residual_deg"]), self.cfg["task"]["axis_deadband_deg"])
            entry, = [e for e in approach if e["event"] == "move_sent" and e["target_forward_m"] > .02]
            self.assertLess(approach.index(heading), approach.index(entry))
            self.assertEqual(entry["target_left_m"], 0.)
            self.assertEqual(entry["dyaw_rad"], 0.)
            self.assertAlmostEqual(rack_mission.wrap(entry["pose"][2]), 0., delta=math.radians(1.8))
        for route in (self.route, self.metric_route):
            scan, = [leg for leg in route["legs"] if leg.get("rack") == "D" and leg.get("action") == "scan"]
            turn, loaded = [leg for leg in route["legs"] if leg.get("action") == "turnaround"]
            self.assertGreater(math.dist(*turn["points"]), 0.1)
            self.assertEqual(turn["points"][-1], scan["points"][0])
            self.assertAlmostEqual(math.remainder(turn["yaw_end_deg"]-turn["yaw_start_deg"], 360.), -177.)
            self.assertAlmostEqual(math.remainder(scan["yaw_end_deg"], 360.), -177.)
            self.assertTrue(loaded["carrying"])
            self.assertAlmostEqual(math.remainder(loaded["yaw_start_deg"], 360.), -177.)
            self.assertAlmostEqual(loaded["yaw_end_deg"], 0.)
            lift, = [leg for leg in route["legs"] if leg.get("rack") == "D" and leg.get("action") == "pickup"]
            self.assertEqual(loaded["points"][0], lift["points"][-1])
            self.assertTrue(all(abs(a-b) > .3 for a,b in zip(*loaded["points"])))
            (mx, my), (nx, ny) = loaded["points"]
            xmin, xmax, ymin, ymax = self.cfg["field"]["start_zone_m"]
            from_xy = ((xmin+xmax)/2 + my, (ymin+ymax)/2 - mx)
            to_xy = ((xmin+xmax)/2 + ny, (ymin+ymax)/2 - nx)
            gap = swept_post_gap((*from_xy, math.radians(loaded["yaw_start_deg"])),
                                 (*to_xy, math.radians(loaded["yaw_end_deg"])), True,
                                 self.cfg["field"]["fixed_posts_m"]["END"])
            self.assertGreater(gap, self.cfg["field"]["tracking_margin_m"] + self.cfg["field"]["post_uncertainty_m"])

    def test_d_rechecks_diagonal_after_reversing_and_can_use_old_unload_lane(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        initial = (*field.pickup("D")[:2], field.pickup_yaw("D"))
        exit_x = rack_mission.reverse_delivery_exit(field, "D", initial)[0]
        plan_turn = rack_mission.loaded_diagonal_turn
        for exit_clear in (True, False):
            with self.subTest(exit_clear=exit_clear):
                log = Mock()
                robot = rack_mission.SimRobot(cfg, log)
                robot.odom[:] = robot.actual[:] = initial
                robot.carrying = True
                mission = rack_mission.Mission(cfg, field, robot, None, log)
                mission.commanded_yaw = initial[2]
                mission.delivered = list("ABC")
                mission.obstacles = {rack: field.dropped_obstacle(rack, index) for rack,index in
                                     (("A", 0), ("B", 1), ("C", 3))}

                def select_at_exit(cfg, field, start, drop, obstacles):
                    if exit_clear and abs(start[0]-exit_x) < .02:
                        return plan_turn(cfg, field, start, drop, obstacles)
                    return None

                with patch.object(rack_mission, "loaded_diagonal_turn", side_effect=select_at_exit) as plan:
                    mission.deliver("D", 2)
                self.assertAlmostEqual(plan.call_args_list[0].args[2][0], initial[0])
                self.assertAlmostEqual(plan.call_args_list[1].args[2][0], exit_x, delta=.02)
                commands = [c.kwargs for c in log.call_args_list if c.args == ("move_sent",) and c.kwargs["carrying"]]
                self.assertLess(commands[0]["target_forward_m"], -.30)
                self.assertEqual(commands[0]["dyaw_rad"], 0.)
                turns = [i for i,c in enumerate(commands) if abs(c["dyaw_rad"]) > math.radians(170.)]
                self.assertEqual(len(turns), 1)
                turn = commands[turns[0]]
                if exit_clear:
                    self.assertEqual(turns[0], 1)
                    self.assertLess(turn["target_forward_m"], -.3)
                    self.assertGreater(turn["target_left_m"], .3)
                else:
                    self.assertGreater(turns[0], 1)
                    self.assertEqual((turn["target_forward_m"], turn["target_left_m"]), (0.,0.))
                self.assertEqual(mission.delivered, list("ABCD"))

    def test_d_corrects_gyro_residual_before_scanning(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        start = (2.12, 0.72, 0.)
        obstacles = {"D": field.racks["D"]}
        scan = rack_mission.select_rack_scan_pose(cfg, field, "D", obstacles, start)
        entry = rack_mission.moving_turn_entry(cfg, field, start, scan, obstacles)
        self.assertTrue(rack_mission.moving_turn_clear(cfg, field, entry, scan, obstacles))
        midpoint = tuple((a+b)/2 for a,b in zip(entry[:2], scan[:2]))
        self.assertFalse(rack_mission.moving_turn_clear(cfg, field, entry, scan, {**obstacles, "C": midpoint}))
        cfg["field"]["start_pose"] = start
        for slip_deg in (8., -1.6):
            with self.subTest(slip_deg=slip_deg):
                robot = rack_mission.SimRobot(cfg, Mock())
                log = Mock()
                mission = rack_mission.Mission(cfg, field, robot, None, log)
                mission.obstacles = obstacles
                move = robot.move

                def slip(dx, dy, angle, **options):
                    move(dx, dy, angle, **options)
                    if options.get("turnaround"):
                        robot.actual[2] -= math.radians(slip_deg)

                with (patch.object(robot, "move", side_effect=slip) as actions,
                      patch.object(rack_mission, "scan_and_approach", side_effect=StopIteration)):
                    with self.assertRaises(StopIteration):
                        mission.pickup("D")
                mixed, = [i for i,c in enumerate(actions.call_args_list) if c.kwargs.get("turnaround")]
                correction = actions.call_args_list[mixed+1].args
                self.assertEqual(correction[:2], (0., 0.))
                self.assertAlmostEqual(math.degrees(correction[2]), slip_deg, delta=0.3)
                event, = [call.kwargs for call in log.call_args_list if call.args == ("turnaround_heading",)]
                self.assertAlmostEqual(event["measured_turn_deg"], event["command_deg"]-slip_deg, delta=.3)
                self.assertAlmostEqual(event["total_turn_deg"], event["command_deg"], delta=.3)
                self.assertLess(abs(event["residual_deg"]), 1.2)

    def test_preview_follows_camera_centering_and_right_compensation(self):
        for key in "ABCD":
            with self.subTest(rack=key):
                legs = [leg for leg in self.route["legs"] if leg["rack"] == key]
                center, = [i for i, leg in enumerate(legs) if leg["name"] == "按码心横移至画面中央"]
                right, = [i for i, leg in enumerate(legs) if leg["name"] == "车身右移 3.5 cm"]
                pickup, = [i for i, leg in enumerate(legs) if leg.get("action") == "pickup"]
                self.assertLess(center, right)
                self.assertLess(right, pickup)
                a, b = legs[right]["points"]
                # In the navigation view +map X is field right, +map Y field forward.
                dx, dy = b[1]-a[1], a[0]-b[0]
                yaw = math.radians(legs[right]["yaw_end_deg"])
                self.assertAlmostEqual(dx*math.cos(yaw) + dy*math.sin(yaw), 0, places=4)
                self.assertAlmostEqual(-dx*math.sin(yaw) + dy*math.cos(yaw), -0.035, places=4)

    def test_start_turns_and_final_body_left_move(self):
        turns = [(i, e["command_deg"]) for i, e in enumerate(self.events) if e["event"] == "heading_turn"]
        start, end = [i for i, e in enumerate(self.events) if e["event"] == "station_verified"]
        self.assertLess(turns[0][0], start)
        self.assertAlmostEqual(turns[0][1], 50)
        self.assertLess(start, turns[1][0])
        self.assertAlmostEqual(turns[1][1], -50)

        last_drop = max(i for i, e in enumerate(self.events) if e["event"] == "delivered")
        slide, = [e for e in self.events[last_drop:turns[-1][0]] if e["event"] == "path"]
        self.assertEqual(slide["rack"], "D")
        x, y, yaw = slide["start"]
        drop_x, drop_y, drop_yaw = self.events[last_drop]["pose"]
        self.assertLess((x-drop_x)*math.cos(drop_yaw) + (y-drop_y)*math.sin(drop_yaw), -0.1)
        final_x, final_y, _ = self.events[end]["pose"]
        dx, dy = final_x-x, final_y-y
        self.assertAlmostEqual(dx*math.cos(yaw) + dy*math.sin(yaw), 0, delta=0.012)
        self.assertAlmostEqual(-dx*math.sin(yaw) + dy*math.cos(yaw), 0.235, delta=0.012)
        self.assertAlmostEqual(turns[-1][1], 45)
        self.assertLess(turns[-1][0], end)

    def test_loaded_b_passes_left_of_c_and_returns_to_slot_two_line(self):
        for events, replay in ((self.events, self.route), (self.metric_events, self.metric_route)):
            path, = [e for e in events if e["event"] == "path" and e["rack"] == "B" and e["carrying"]]
            enter, past, drop = path["waypoints"]
            self.assertAlmostEqual(enter[0], path["start"][0])
            self.assertAlmostEqual(enter[1], .80)
            self.assertEqual(enter[1], past[1])
            self.assertGreater(past[0], 1.695 + .075 + .115 + .11)
            self.assertEqual(drop, [2.75, .72])
            self.assertTrue(rack_mission.shallow_translation(drop[0]-past[0], drop[1]-past[1]))
            leg, = [leg for leg in replay["legs"] if leg["name"] == "运送 B 架"]
            self.assertEqual([p[0] for p in leg["points"][1:]], [.20, .20, .28])

            # Verify the carried envelope over simulated true positions during
            # each translation, including residual yaw and odometry drift.
            previous = self.cfg["field"]["start_pose"]
            rack, gaps = None, []
            for event in events:
                if event["event"] == "stage" and event.get("rack"):
                    rack = event["rack"]
                if event["event"] == "odometry":
                    current = event["true_pose"]
                    if rack == "B" and event["carrying"]:
                        gaps.append(swept_post_gap(previous, current, True, (1.695, .315, .075, .185)))
                    previous = current
            self.assertGreater(min(gaps), .11)

    def test_shallow_delivery_and_short_empty_route_to_c(self):
        for events, replay in ((self.events, self.route), (self.metric_events, self.metric_route)):
            for leg in replay["legs"]:
                if leg.get("action") == "turnaround":
                    continue
                for a, b in zip(leg["points"], leg["points"][1:]):
                    self.assertTrue(rack_mission.shallow_translation(b[0]-a[0], b[1]-a[1]))
            for rack in "AC":
                path, = [e for e in events if e["event"] == "path" and e["rack"] == rack and e["carrying"]]
                final = path["waypoints"][-1]
                previous = path["waypoints"][-2]
                self.assertGreater(abs(final[0]-previous[0]), .26)
                self.assertAlmostEqual(previous[0], path["start"][0], delta=.002)
                if rack == "C":
                    _, side = rack_mission.rotated(final[0]-previous[0], final[1]-previous[1], -path["start"][2])
                    self.assertAlmostEqual(side, 0.)
                else:
                    self.assertAlmostEqual(previous[1], final[1])
                at_path = events.index(path)
                entry = next(i for i in range(at_path, len(events)) if events[i]["event"] == "stage"
                             and events[i]["stage"] == "放下")
                lateral, longitudinal = [e for e in events[at_path:entry] if e["event"] == "move_sent"]
                self.assertLess(abs(lateral["target_forward_m"]), .01)
                self.assertGreater(abs(lateral["target_left_m"]), .20)
                self.assertGreater(longitudinal["target_forward_m"], .7)
                if rack == "C":
                    self.assertEqual(longitudinal["target_left_m"], 0.)
                else:
                    self.assertLess(abs(longitudinal["target_left_m"]), .01)
            leg, = [l for l in replay["legs"] if l["name"] == "前往 C 架"]
            p = leg["points"]
            self.assertTrue(all(b[0] >= a[0] for a, b in zip(p, p[1:])))
            self.assertLess(rack_mission.route_length(p[0], p[1:]), 1.63)

    def test_d_route_clears_start_post(self):
        field = self.cfg["field"]
        post = field["fixed_posts_m"]["START"]
        self.assertEqual(post[2:], [0.065, 0.065])
        nominal, actual = {False: [], True: []}, {False: [], True: []}
        x0, x1, y0, y1 = field["start_zone_m"]
        for leg in self.route["legs"]:
            if leg["rack"] != "D":
                continue
            points = [(my+(x0+x1)/2, (y0+y1)/2-mx) for mx, my in leg["points"]]
            yaw = math.radians(leg["yaw_start_deg"])
            poses = [(*point, yaw) for point in points]
            end_pose = (*points[-1], math.radians(leg["yaw_end_deg"]))
            if leg.get("action") == "turnaround":
                poses[-1] = end_pose
            else:
                poses.append(end_pose)
            for a, b in zip(poses, poses[1:]):
                nominal[leg["carrying"]].append(swept_post_gap(a, b, leg["carrying"], post))

        active_rack = None
        last = field["start_pose"]
        for event in self.events:
            if event["event"] == "stage" and event.get("rack"):
                active_rack = event["rack"]
            if event["event"] == "odometry":
                pos = event["true_pose"]
                if active_rack == "D":
                    carrying = event["carrying"]
                    actual[carrying].append(swept_post_gap(last, pos, carrying, post))
                last = pos
        for name, trace in (("planned", nominal), ("simulated", actual)):
            for loaded, gaps in trace.items():
                with self.subTest(trace=name, loaded=loaded):
                    self.assertTrue(gaps)
                    self.assertGreater(min(gaps), 0.085)

    def test_single_rack_d_stops_at_scan(self):
        with tempfile.TemporaryDirectory() as output:
            result = subprocess.run(
                [sys.executable, "-B", "exmaple/rack_qr_scan.py", "simulate", "--target", "D",
                 "--config", str(self.metric_config), "--no-lidar", "--output", output],
                cwd=WORKSPACE, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            run, = Path(output).iterdir()
            events = [json.loads(row) for row in (run / "events.jsonl").read_text().splitlines()]
        at_scan, = [i for i, e in enumerate(events) if e["event"] == "simulated_qr" and "rack_alignment" in e]
        evidence = events[at_scan]["rack_alignment"]
        self.assertAlmostEqual(evidence["front_gap_m"], 0.28, delta=0.05)
        self.assertAlmostEqual(evidence["lens_range_m"], 0.28, delta=0.05)
        self.assertFalse(any(e["event"] in ("odometry", "delivered") for e in events[at_scan+1:]))

    def test_bc_reaches_end_after_withdrawal_with_a_still_in_place(self):
        with tempfile.TemporaryDirectory() as output:
            result = subprocess.run(
                [sys.executable, "-B", "exmaple/rack_mission.py", "simulate", "--no-lidar",
                 "--config", "field.json", "--racks", "BC", "--output", output],
                cwd=WORKSPACE, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            log, = Path(output).glob("*/events.jsonl")
            events = [json.loads(row) for row in log.read_text().splitlines()]
        self.assertEqual([e["rack"] for e in events if e["event"] == "delivered"], ["B", "C"])
        self.assertTrue(any(e["event"] == "station_verified" and e["station"] == "END" for e in events))

    def test_partial_course_in_narrow_layout_turns_before_entering_end_view(self):
        for racks in ("BD", "BCD"):
            with self.subTest(racks=racks), tempfile.TemporaryDirectory() as output:
                layout = json.loads((WORKSPACE / "field.json").read_text())
                # Earlier calibrated layout with a narrower END approach.
                layout["field"]["drop_centers_m"] = [[2.73, 1.10], [2.73, 0.59], [2.39, 1.10], [2.39, 0.625]]
                config = Path(output) / "narrow_field.json"
                config.write_text(json.dumps(layout))
                result = subprocess.run(
                    [sys.executable, "-B", "exmaple/rack_mission.py", "simulate", "--no-lidar",
                     "--config", str(config), "--racks", racks, "--output", output],
                    cwd=WORKSPACE, capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                log, = Path(output).glob("*/events.jsonl")
                events = [json.loads(row) for row in log.read_text().splitlines()]
            self.assertEqual([e["rack"] for e in events if e["event"] == "delivered"], list(racks))
            approach, = [i for i, e in enumerate(events) if e.get("event") == "stage"
                         and e["stage"] == "保持朝向驶至 END 观察位"]
            for e in events[approach:]:
                if e["event"] == "move_sent":
                    self.assertEqual(e["dyaw_rad"], 0.)
                    self.assertLess(abs(rack_mission.wrap(e["pose"][2] - math.pi/2)), math.radians(2))
            self.assertTrue(any(e["event"] == "station_verified" and e["station"] == "END"
                                for e in events[approach:]))

    def test_reach_c_with_b_still_in_place(self):
        with tempfile.TemporaryDirectory() as output:
            result = subprocess.run(
                [sys.executable, "-B", "exmaple/rack_mission.py", "simulate", "--no-lidar",
                 "--config", str(self.metric_config), "--racks", "C", "--output", output],
                cwd=WORKSPACE, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            run, = Path(output).iterdir()
            events = [json.loads(line) for line in (run/"events.jsonl").read_text().splitlines()]
        scan, = [e["rack_alignment"] for e in events if "rack_alignment" in e]
        aligned, = [e for e in events if e["event"] == "fork_line_ready"]
        self.assertAlmostEqual(scan["image_x_fraction"], 0.45, delta=0.025)
        self.assertAlmostEqual(scan["front_gap_m"], 0.28, delta=0.05)
        self.assertAlmostEqual(scan["lens_range_m"], 0.28, delta=0.05)
        self.assertGreater(abs(scan["scan_yaw_rad"]), math.radians(2))
        self.assertLessEqual(abs(aligned["lateral_error_m"]), self.cfg["task"]["dock_tolerance_m"])

    def test_pixel_centering_at_c_requires_moving_b_first(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        with self.assertRaisesRegex(ValueError, "先搬走 B 架"):
            rack_mission.select_rack_scan_pose(cfg, field, "C", field.racks, field.start)
        obstacles = {key: place for key, place in field.racks.items() if key != "B"}
        scan = rack_mission.select_rack_scan_pose(cfg, field, "C", obstacles, field.start)
        self.assertEqual(field.approach("C"), scan)


if __name__ == "__main__":
    unittest.main()

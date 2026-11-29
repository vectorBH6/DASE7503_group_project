import contextlib
import io
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch


WORKSPACE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORKSPACE / "exmaple"))
import rack_mission as rm


class TransitToleranceTest(unittest.TestCase):
    def setUp(self):
        cfg = rm.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rm.Field(cfg["field"], cfg["robot"])
        self.log = Mock()
        self.robot = rm.SimRobot(cfg, self.log)
        self.mission = rm.Mission(cfg, field, self.robot, None, self.log)
        self.mission.obstacles.pop("B")
        self.robot.carrying = True
        # After carrying B past C, return laterally to B's unload line.
        self.robot.odom[:] = self.robot.actual[:] = (2.015, .800, 0.)
        self.goal = (2.015, .720, 0.)
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def move_with_timeout(self, remaining, yaw_deg=-.4):
        def stopped(dx, dy, dyaw, **options):
            self.assertEqual(dyaw, 0.)
            # Simulate measured travel, retaining the shortfall in the
            # commanded direction; heading is still an IMU measurement.
            fraction = 1 - remaining / math.hypot(dx, dy)
            vx, vy = rm.rotated(dx*fraction, dy*fraction, self.robot.odom[2])
            for pose in (self.robot.odom, self.robot.actual):
                pose[0] += vx
                pose[1] += vy
                pose[2] -= math.radians(yaw_deg)
            raise rm.StoppedTranslationTimeout("ESP32 动作 21 执行超时", 21, remaining, math.radians(yaw_deg))
        return self.enterContext(patch.object(self.robot, "move", side_effect=stopped))

    def test_parked_inside_transit_tolerance_finishes_waypoint_without_replay(self):
        # 16 mm is inside the ordinary 2 cm tolerance, outside the old 12 mm.
        move = self.move_with_timeout(.016)
        with patch.object(rm, "read_offset_line", side_effect=AssertionError("unexpected operator prompt")):
            self.mission.move_to(self.goal, transit=True)
        move.assert_called_once()
        self.assertAlmostEqual(math.dist(self.mission.pose()[:2], self.goal[:2]), .016)

    def test_operator_can_skip_waypoint_once_with_larger_stopped_error(self):
        self.mission.prompt_offset = True
        move = self.move_with_timeout(.025)
        with patch.object(rm, "read_offset_line", return_value="c") as answer:
            self.mission.move_to(self.goal, transit=True)
        answer.assert_called_once()
        move.assert_called_once()
        decisions = [call.kwargs["decision"] for call in self.log.call_args_list
                     if call.args == ("operator_decision",)]
        self.assertEqual(decisions, ["continue"])

    def test_operator_can_abort_at_a_stopped_waypoint(self):
        self.mission.prompt_offset = True
        move = self.move_with_timeout(.025)
        with patch.object(rm, "read_offset_line", return_value="q") as answer:
            with self.assertRaisesRegex(RuntimeError, "操作员终止"):
                self.mission.move_to(self.goal, transit=True)
        answer.assert_called_once()
        move.assert_called_once()

    def test_auto_mode_stops_outside_transit_tolerance(self):
        move = self.move_with_timeout(.025)
        with self.assertRaises(RuntimeError):
            self.mission.move_to(self.goal, transit=True)
        move.assert_called_once()

    def test_short_alignment_with_no_travel_cannot_pass_on_tolerance_alone(self):
        move = self.move_with_timeout(.010, yaw_deg=0.)
        with self.assertRaises(RuntimeError):
            self.mission.translate(0., -.010, precision=True)
        move.assert_called_once()
        self.assertEqual(self.mission.pose()[:2], (2.015, .800))


if __name__ == "__main__":
    unittest.main()

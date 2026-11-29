import contextlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

WORKSPACE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORKSPACE / "exmaple"))
import rack_mission


def command(output):
    return ["exmaple/rack_mission.py", "simulate", "--config", str(WORKSPACE / "field.json"),
            "--no-lidar", "--prompt-offset", "--output", str(output)]


def events(output):
    trace, = Path(output).glob("*/events.jsonl")
    return [json.loads(line) for line in trace.read_text().splitlines()]


class RackOffsetTest(unittest.TestCase):
    def run_with_input(self, lines, expected_status):
        with tempfile.TemporaryDirectory() as output:
            result = subprocess.run([sys.executable, "-B", *command(output)], cwd=WORKSPACE,
                                    capture_output=True, text=True, timeout=15, input=lines)
            self.assertEqual(result.returncode, expected_status, result.stdout + result.stderr)
            return events(output)

    def test_strafe_at_each_rack_then_start_vision(self):
        trace = self.run_with_input("nan\n2\n\n-1\n\n", 0)
        rejected = [(e["rack"], e["entered"]) for e in trace if e["event"] == "manual_offset_rejected"]
        self.assertEqual(rejected, [("A", "nan")])
        applied = [e for e in trace if e["event"] == "manual_offset_applied"]
        self.assertEqual([(e["rack"], e["requested_right_cm"]) for e in applied],
                         [("A", 2), ("B", 0), ("C", -1), ("D", 0)])
        for e in applied:
            key = e["rack"]
            with self.subTest(rack=key):
                prompts = [i for i, row in enumerate(trace) if row["event"] == "stage"
                           and row["stage"] == "等待架前横移输入" and row.get("rack") == key]
                prompt, = prompts
                requested, = [i for i, row in enumerate(trace) if row["event"] == "manual_offset_requested"
                              and row.get("rack") == key]
                moved = trace.index(e)
                first_scan = next(i for i, row in enumerate(trace)
                                  if row["event"] == "dock_error" and row["text"].startswith("RACK"+key+"_"))
                self.assertLess(prompt, requested)
                self.assertLess(requested, moved)
                self.assertLess(moved, first_scan)
                self.assertFalse(any(row["event"] == "odometry" for row in trace[prompt:requested]))
                actual_moves = [row for row in trace[requested:moved] if row["event"] == "odometry"]
                self.assertEqual(len(actual_moves), int(e["requested_right_cm"] != 0))
                x, y, yaw = e["pose_before"]
                dx, dy = e["pose_after"][0] - x, e["pose_after"][1] - y
                self.assertAlmostEqual(dx*math.cos(yaw) + dy*math.sin(yaw), 0)
                right_cm = 100*(dx*math.sin(yaw) - dy*math.cos(yaw))
                self.assertAlmostEqual(right_cm, e["actual_right_cm"])
                self.assertAlmostEqual(right_cm, e["requested_right_cm"])
        self.assertEqual(trace[-1]["stage"], "完成")

    def test_eof_at_first_prompt_leaves_robot_parked(self):
        trace = self.run_with_input("", 1)
        prompted = next(i for i, e in enumerate(trace) if e.get("stage") == "等待架前横移输入")
        self.assertFalse(any(e["event"] in ("odometry", "manual_offset_applied", "dock_error", "delivered")
                             for e in trace[prompted:]))
        self.assertEqual(trace[-1]["event"], "failed")
        self.assertEqual(trace[-1]["error_type"], "EOFError")

    def test_old_game_limit_does_not_interrupt_slow_automatic_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = json.loads((WORKSPACE / "field.json").read_text())
            cfg["task"]["time_limit_s"] = 180.
            cfg["robot"].update(linear_mps=.08, precision_mps=.06, dock_mps=.04)
            path = Path(tmp) / "slow-field.json"
            path.write_text(json.dumps(cfg))
            output = Path(tmp) / "runs"
            result = subprocess.run(
                [sys.executable, "-B", "exmaple/rack_mission.py", "simulate", "--no-lidar",
                 "--config", str(path), "--output", str(output)],
                cwd=WORKSPACE, capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            trace = events(output)
        self.assertGreater(max(e["simulated_s"] for e in trace if e["event"] == "odometry"), 180)
        self.assertEqual(trace[-1]["stage"], "完成")
        self.assertNotIn("elapsed_s", trace[-1])

    def test_can_apply_only_the_requested_blocked_strafe(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        cfg["field"]["start_pose"] = rack_mission.select_rack_scan_pose(cfg, field, "D", field.racks)
        records = []
        def log(event, **values):
            records.append(dict(event=event, **values))

        robot = rack_mission.SimRobot(cfg, log)
        mission = rack_mission.Mission(cfg, field, robot, None, log, prompt_offset=True)
        with (patch.object(field, "segment_clear", return_value=False),
              patch.object(rack_mission, "read_offset_line", side_effect=["8", "c"]),
              patch.object(robot, "move", wraps=robot.move) as move,
              contextlib.redirect_stdout(io.StringIO())):
            mission.manual_offset("D")
        move.assert_called_once_with(0., -0.08, 0., precision=True, verify_heading=False, withdrawal=False)
        decision, = [row for row in records if row["event"] == "operator_decision"]
        self.assertEqual(decision["decision"], "continue")
        applied, = [row for row in records if row["event"] == "manual_offset_applied"]
        self.assertEqual(applied["requested_right_cm"], 8)

    def test_chassis_fault_while_waiting_propagates_before_any_motion(self):
        cfg = rack_mission.load_config(WORKSPACE / "field.json", no_lidar=True)
        field = rack_mission.Field(cfg["field"], cfg["robot"])
        robot = rack_mission.SimRobot(cfg, lambda *a, **kw: None)
        mission = rack_mission.Mission(cfg, field, robot, None, robot.log, prompt_offset=True)
        with (patch.object(rack_mission, "read_offset_line", side_effect=RuntimeError("底盘状态超时")),
              patch.object(robot, "move") as move, contextlib.redirect_stdout(io.StringIO())):
            with self.assertRaisesRegex(RuntimeError, "底盘状态超时"):
                mission.confirm_override("地图提示净空不足", "向右平移 3 cm")
            move.assert_not_called()


if __name__ == "__main__":
    unittest.main()

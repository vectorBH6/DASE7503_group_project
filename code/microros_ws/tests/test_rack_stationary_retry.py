import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exmaple"))
from rack_mission import Mission
from rack_qr_scan import VisionCalibrationError, VisionTimeout, observe_target


class StationaryRetryTest(unittest.TestCase):
    def setUp(self):
        self.log = Mock()
        self.robot = Mock()
        self.vision = Mock()
        self.mission = Mission({"task": {"qr_timeout_s": 6.}}, SimpleNamespace(racks={}, start=(0., 0., 0.)),
                               self.robot, self.vision, self.log)

    def test_initial_and_pinned_rack_use_up_to_two_short_retries(self):
        for expected, misses in (("RACKD", 1), ("RACKC_8DSA", 2)):
            with self.subTest(expected=expected):
                text = "RACKD_VI32" if expected == "RACKD" else expected
                # A scattered match has fresh camera frames but forbids turning to search.
                miss = VisionTimeout("incomplete", can_search=False, has_fresh_frames=True)
                self.vision.observe.side_effect = [miss]*misses + [{"text": text}]
                self.assertEqual(observe_target(self.mission, expected, metric=False)["text"], text)
                self.assertEqual(self.vision.observe.call_args_list,
                                 [call(expected, timeout=t, metric=False) for t in [6.] + [2.]*misses])
                self.assertEqual(self.log.call_args_list,
                                 [call("qr_stationary_retry", expected=expected, retry=n+1, timeout_s=2.)
                                  for n in range(misses)])
                self.assertEqual(self.robot.mock_calls, [])
                self.vision.reset_mock()
                self.log.reset_mock()

    def test_exhaustion_and_disconnect_do_not_spend_an_extra_retry(self):
        fresh = VisionTimeout("no match", has_fresh_frames=True)
        offline = VisionTimeout("camera offline", can_search=False)
        for errors in ([fresh]*3, [offline], [fresh, offline], [VisionCalibrationError("invalid camera")]):
            with self.subTest(errors=errors):
                self.vision.observe.side_effect = errors
                with self.assertRaisesRegex(RuntimeError, str(errors[-1])):
                    observe_target(self.mission, "RACKB", metric=False)
                self.assertEqual(self.vision.observe.call_count, len(errors))
                self.assertEqual(self.robot.mock_calls, [])
                self.vision.reset_mock()

    def test_invalid_payload_and_station_scan_do_not_trigger_rack_retries(self):
        self.vision.observe.return_value = {"text": "RACKD_ABCD"}
        with self.assertRaisesRegex(RuntimeError, "码文不符"):
            observe_target(self.mission, "RACKD_VI32", metric=False)
        self.vision.observe.reset_mock()
        self.vision.observe.side_effect = VisionTimeout("no match", has_fresh_frames=True)
        with self.assertRaisesRegex(RuntimeError, "no match"):
            observe_target(self.mission, "END", metric=False)
        self.vision.observe.assert_called_once_with("END", timeout=6., metric=False)
        self.log.assert_not_called()

    def test_interactive_rack_still_prompts_immediately(self):
        self.mission.prompt_offset = True
        self.mission.confirm_retry = Mock(side_effect=RuntimeError("operator stopped"))
        self.vision.observe.side_effect = VisionTimeout("no match", has_fresh_frames=True)
        with self.assertRaisesRegex(RuntimeError, "operator stopped"):
            observe_target(self.mission, "RACKA", metric=False)
        self.mission.confirm_retry.assert_called_once()
        self.vision.observe.assert_called_once_with("RACKA", timeout=6., metric=False)
        self.log.assert_not_called()

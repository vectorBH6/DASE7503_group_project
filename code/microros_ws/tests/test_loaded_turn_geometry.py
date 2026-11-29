import math
from pathlib import Path
import sys
import unittest


WORKSPACE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORKSPACE / "exmaple"))
import rack_mission as rm


class LoadedTurnGeometryTest(unittest.TestCase):
    def setUp(self):
        self.cfg = rm.load_config(WORKSPACE / "field.json", no_lidar=True)
        self.field = rm.Field(self.cfg["field"], self.cfg["robot"])
        self.placed = {key: self.field.dropped_obstacle(key, slot)
                       for key, slot in (("A", 0), ("B", 1), ("C", 3))}
        self.drop = self.field.drop(2)

    def test_pickup_trim_only_changes_the_d_chassis_heading(self):
        self.assertEqual(self.cfg["field"]["d_pickup_turn_trim_deg"], 3.)
        for trim in (0., 1., 3.):
            with self.subTest(trim=trim):
                field = rm.Field({**self.cfg["field"], "d_pickup_turn_trim_deg": trim}, self.cfg["robot"])
                for rack in "ABC":
                    self.assertEqual(field.pickup_yaw(rack), 0.)
                self.assertAlmostEqual(rm.wrap(field.pickup_yaw("D") - math.radians(-180. + trim)), 0.)
                self.assertEqual(field.pickup("D"), self.field.pickup("D"))
                self.assertAlmostEqual(field.pickup("D")[2], math.pi)
                self.assertEqual(field.drop(2)[2], 0.)

    def test_turn_from_lift_and_reverse_exit_ends_on_slot_three_line(self):
        for x, y, heading in ((1.085, 1.605, -177), (1.085, 1.605, 180), (1.065, 1.620, -179),
                              (1.105, 1.585, 178.2), (1.44, 1.605, 180)):
            start = (x, y, math.radians(heading))
            with self.subTest(start=start):
                goal = rm.loaded_diagonal_turn(self.cfg, self.field, start, self.drop, self.placed)
                self.assertIsNotNone(goal)
                self.assertGreater(goal[0], 1.80)
                self.assertLess(goal[0], 1.91)
                self.assertEqual(goal[1:], self.drop[1:])
                self.assertTrue(self.field.segment_clear(goal, self.drop, self.placed, carrying=True))
                # Even if X gets there before Y (or vice versa), the loaded
                # rig has enough room to turn at every intermediate centre.
                for u in (0., .25, .5, .75, 1.):
                    for v in (0., .25, .5, .75, 1.):
                        centre = (x + u*(goal[0]-x), y + v*(goal[1]-y))
                        self.assertTrue(self.field.rotation_clear(centre, self.placed, carrying=True))

    def test_obstacle_off_diagonal_can_block_one_axis_arriving_first(self):
        start = (1., 1.58, math.pi)
        goal = (1.85, .70, 0.)
        obstacle = {"A": (1.86, 1.65)}
        self.assertTrue(self.field._clear(start[:2], goal[:2], self.field._boxes(obstacle, .327), .327))
        self.assertFalse(rm.loaded_turn_sweep_clear(self.cfg, self.field, start, goal, obstacle))

    def test_declines_blocked_partial_course_wall_and_non_half_turn(self):
        start = self.field.pickup("D")
        uncollected = {k: pos for k, pos in self.field.racks.items() if k != "D"}
        for pose, obstacles in ((start, uncollected), ((1.1, 1.87, math.pi), self.placed),
                                ((1.1, 1.6, 0.), self.placed), ((1.1, self.drop[1], math.pi), self.placed)):
            with self.subTest(pose=pose):
                self.assertIsNone(rm.loaded_diagonal_turn(self.cfg, self.field, pose, self.drop, obstacles))


if __name__ == "__main__":
    unittest.main()

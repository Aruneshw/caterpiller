import math
import unittest
from sandnav.geometry import deproject, expected_depth, depth_evidence
from sandnav.terrain import Grid, Terrain
from sandnav.planning import astar
from sandnav.odometry import skid_velocity, slip_ratio
from sandnav.safety import Supervisor, SafetyInput
from sandnav.simulation import scenario


class GeometryTests(unittest.TestCase):
    def test_deproject(self):
        self.assertEqual(deproject(11, 22, 2, 10, 10, 1, 2), (2, 4, 2))

    def test_ray_and_invalid_depth(self):
        self.assertAlmostEqual(expected_depth(0, 1, (1, 1, 0, 0), (0, 1, 0, -1)), 1)
        self.assertIsNone(expected_depth(0, 0, (1, 1, 0, 0), (0, 1, 0, -1)))
        self.assertEqual(depth_evidence(None, 1), "unknown")
        self.assertEqual(depth_evidence(1.2, 1), "possible_drop")


class MappingTests(unittest.TestCase):
    def test_unknown_and_sticky_crater(self):
        grid = Grid(2, 2)
        c = grid.cell(0, 0)
        c.observe(None, 0)
        self.assertFalse(c.traversable(0))
        c.observe(-.1, 1)
        c.observe(0, 2)
        self.assertEqual(c.category, Terrain.NEGATIVE)
        self.assertFalse(c.traversable(2))

    def test_path_does_not_use_unknown(self):
        g = Grid(5, 3)
        for x in range(5):
            for _ in range(2):
                g.cell(x, 1).observe(0, 1)
        self.assertEqual(len(astar(g, (0, 1), (4, 1), 1)), 5)
        g.cell(2, 1).observe(-.2, 1)
        self.assertIsNone(astar(g, (0, 1), (4, 1), 1))
        self.assertIsNone(astar(g, (0, 1), (4, 1), 10))


class MotionTests(unittest.TestCase):
    def test_skid_and_slip(self):
        self.assertEqual(skid_velocity([1, 1], [2, 2], 1), (1.5, 1))
        self.assertAlmostEqual(slip_ratio(-1, -.8, True, 0), .2)
        self.assertIsNone(slip_ratio(1, .8, False, 0))
        self.assertIsNone(slip_ratio(1, .8, True, 1))

    def test_safety_latches(self):
        s = Supervisor()
        data = SafetyInput(1, 1, True, True, True, True, False, 2, .2, .5, .2, .2)
        self.assertTrue(s.evaluate(data)[0])
        data.depth_valid = False
        self.assertFalse(s.evaluate(data)[0])
        data.depth_valid = True
        self.assertFalse(s.evaluate(data)[0])
        s.reset()
        self.assertTrue(s.evaluate(data)[0])
        data.physical_mode = True
        self.assertFalse(s.evaluate(data)[0])

    def test_nan_fails_closed(self):
        s = Supervisor()
        data = SafetyInput(1, 1, True, True, True, True, False, math.nan, .2, .5, .2, .2)
        self.assertFalse(s.evaluate(data)[0])

    def test_scenarios_deterministic(self):
        a, b = scenario(42), scenario(42)
        self.assertEqual((a["path_found"], a["path_cells"]), (b["path_found"], b["path_cells"]))
        self.assertEqual(a["centerline_collisions"], 0)


if __name__ == "__main__":
    unittest.main()

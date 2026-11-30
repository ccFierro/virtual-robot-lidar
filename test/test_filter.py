import math
import unittest

from sensor_msgs.msg import LaserScan
from virtual_robot_lidar.lidar import filter_scan


class FilterTests(unittest.TestCase):
    def test_preserves_no_return_and_sector(self):
        raw = LaserScan()
        raw.angle_min, raw.angle_increment = -1.0, 1.0
        raw.range_min, raw.range_max = 0.05, 6.0
        raw.ranges = [0.2, math.inf, 2.0]
        scan = filter_scan(raw, "laser_link", 0.1, 3.0, 0.0, 1.0, True)
        self.assertEqual(len(scan.ranges), 3)
        self.assertTrue(math.isinf(scan.ranges[0]))
        self.assertTrue(math.isinf(scan.ranges[1]))
        self.assertEqual(scan.ranges[2], 2.0)

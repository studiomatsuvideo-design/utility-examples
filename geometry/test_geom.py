import unittest

import geom


class TestGeom(unittest.TestCase):
    def test_interval_overlap_pair(self):
        self.assertEqual(geom.overlaps({"a": [0, 3], "b": [2, 5]}), [("a", "b")])

    def test_boundary_touch_is_not_overlap(self):
        self.assertEqual(geom.overlaps({"a": [0, 3], "b": [3, 5]}), [])

    def test_xyxy_left_right_separated(self):
        self.assertEqual(
            geom.overlaps({"a": [0, 0, 1, 1], "b": [2, 0, 3, 1]}),
            [],
        )

    def test_empty_boxes(self):
        self.assertEqual(geom.overlaps({}), [])

    def test_mixed_script_width(self):
        self.assertAlmostEqual(geom._text_px_width("Aあ", 10), 16.6, places=4)


if __name__ == "__main__":
    unittest.main()

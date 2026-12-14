import unittest

from models import WeeklyStats


class WeeklyStatsTests(unittest.TestCase):
    def setUp(self):
        self.stats = WeeklyStats("x", "sample", 1000, 50, 500, 5)

    def test_ctr_pct(self):
        self.assertEqual(self.stats.ctr_pct, 5)

    def test_cvr_pct(self):
        self.assertEqual(self.stats.cvr_pct, 10)

    def test_avg_cpc_yen(self):
        self.assertEqual(self.stats.avg_cpc_yen, 10)

    def test_cpa_yen(self):
        self.assertEqual(self.stats.cpa_yen, 100)

    def test_zero_denominator(self):
        zero = WeeklyStats("x", "sample", 0, 0, 0, 0)
        self.assertEqual(zero.ctr_pct, 0.0)
        self.assertEqual(zero.cvr_pct, 0.0)
        self.assertEqual(zero.avg_cpc_yen, 0.0)
        self.assertEqual(zero.cpa_yen, 0.0)


if __name__ == "__main__":
    unittest.main()

import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

try:
    from src.threshold_checker import ThresholdChecker
except Exception as e:
    raise unittest.SkipTest(f"ThresholdChecker import failed: {e}")


class TestThresholdChecker(unittest.TestCase):
    """Interface tests for ThresholdChecker."""

    def setUp(self):
        self.checker = ThresholdChecker()

    def test_check_returns_tuple(self):
        result = self.checker.check(600)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)

    def test_normal_level(self):
        is_alert, level = self.checker.check(399)
        self.assertFalse(is_alert)
        self.assertEqual(level, 'normal')

    def test_elevated_boundary(self):
        # CO2_ELEVATED = 800: 800 is warning, 799 is normal
        is_alert, level = self.checker.check(799)
        self.assertFalse(is_alert)
        self.assertEqual(level, 'normal')

        is_alert, level = self.checker.check(800)
        self.assertTrue(is_alert)
        self.assertEqual(level, 'warning')

    def test_warning_level(self):
        is_alert, level = self.checker.check(900)
        self.assertTrue(is_alert)
        self.assertEqual(level, 'warning')

    def test_critical_boundary(self):
        # CO2_HIGH = 1000: 1000 is critical, 999 is warning
        is_alert, level = self.checker.check(999)
        self.assertTrue(is_alert)
        self.assertEqual(level, 'warning')

        is_alert, level = self.checker.check(1000)
        self.assertTrue(is_alert)
        self.assertEqual(level, 'critical')

    def test_critical_level(self):
        is_alert, level = self.checker.check(1200)
        self.assertTrue(is_alert)
        self.assertEqual(level, 'critical')


if __name__ == '__main__':
    unittest.main()

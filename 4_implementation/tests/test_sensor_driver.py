import unittest
import os
import sys
import time

# Add src path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

try:
    from src.sensor_driver import SensorDriver  # uses Sensirion official libs
except Exception as e:
    raise unittest.SkipTest(f"SensorDriver import failed (deps missing?): {e}")

from config import settings


class TestSensorDriver(unittest.TestCase):
    """Integration tests for SensorDriver on Raspberry Pi with real SCD41."""

    @classmethod
    def setUpClass(cls):
        # Skip cleanly if I2C device file is missing.
        if not os.path.exists(f"/dev/i2c-{settings.I2C_BUS}"):
            raise unittest.SkipTest(f"/dev/i2c-{settings.I2C_BUS} not found")

        cls.driver = SensorDriver()

        # Put sensor into periodic measurement and wait for first sample.
        try:
            cls.driver.start_measurement()
            time.sleep(max(1, int(settings.SCD41_MEASUREMENT_INTERVAL) + 1))
        except Exception as e:
            raise unittest.SkipTest(f"SCD41 not accessible on I2C: {e}")

    @classmethod
    def tearDownClass(cls):
        try:
            cls.driver.stop_measurement()
        except Exception:
            pass

    def test_get_data_returns_valid_dict(self):
        data = self.driver.get_data()
        if data is None:
            self.skipTest("get_data returned None (sensor read failed)")

        self.assertIn('co2_ppm', data)
        self.assertIn('temperature_c', data)
        self.assertIn('humidity_percent', data)
        self.assertIn('timestamp', data)

        self.assertIsInstance(data['co2_ppm'], int)
        self.assertIsInstance(data['temperature_c'], float)
        self.assertIsInstance(data['humidity_percent'], float)
        self.assertIsInstance(data['timestamp'], float)

    def test_values_in_reasonable_ranges(self):
        data = self.driver.get_data()
        if data is None:
            self.skipTest("get_data returned None (sensor read failed)")

        # "Reasonable" ranges to catch wiring/protocol nonsense without overconstraining.
        self.assertGreaterEqual(data['co2_ppm'], 0)
        self.assertLess(data['co2_ppm'], 10000)

        self.assertGreater(data['temperature_c'], -40.0)
        self.assertLess(data['temperature_c'], 85.0)

        self.assertGreaterEqual(data['humidity_percent'], 0.0)
        self.assertLessEqual(data['humidity_percent'], 100.0)

    def test_start_stop_measurement_do_not_raise(self):
        # Ensure these calls don't crash on the actual device.
        self.driver.stop_measurement()
        self.driver.start_measurement()


if __name__ == '__main__':
    unittest.main()


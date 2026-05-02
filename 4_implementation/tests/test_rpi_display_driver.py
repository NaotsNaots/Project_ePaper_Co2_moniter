import unittest
import os
import sys
import time

# Add src path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

try:
    from src.display_driver import DisplayDriver, WAVESHARE_AVAILABLE
except Exception as e:
    raise unittest.SkipTest(f"DisplayDriver import failed: {e}")


class TestDisplayDriverRpi(unittest.TestCase):
    """Raspberry Pi execution tests for e-Paper display driver."""

    @classmethod
    def setUpClass(cls):
        # Prefer running only when Waveshare library is actually available,
        # otherwise this becomes a mostly-noop GPIO fallback.
        if not WAVESHARE_AVAILABLE:
            raise unittest.SkipTest("waveshare_epd not available on this system")

        # SPI device existence is a good proxy for running on a Pi with SPI enabled.
        if not (os.path.exists("/dev/spidev0.0") or os.path.exists("/dev/spidev0.1")):
            raise unittest.SkipTest("SPI device /dev/spidev0.* not found (SPI disabled?)")

        cls.driver = DisplayDriver()
        if cls.driver.epd is None:
            raise unittest.SkipTest("EPD failed to initialize")

    def test_render_normal_updates_last_render_time(self):
        before = self.driver.last_render_time
        data = {"co2_ppm": 650, "temperature_c": 21.5, "humidity_percent": 45.0}
        self.driver.render_normal(data, "normal")
        # render_normal catches exceptions internally; this assert ensures it actually rendered.
        self.assertGreater(self.driver.last_render_time, before)

    def test_render_alert_updates_last_render_time(self):
        before = self.driver.last_render_time
        self.driver.render_alert("high", "CO2: 1250ppm")
        self.assertGreater(self.driver.last_render_time, before)

    def test_sleep_does_not_raise(self):
        # Some EPD implementations require a short delay after init.
        time.sleep(0.2)
        self.driver.sleep()


if __name__ == "__main__":
    unittest.main()


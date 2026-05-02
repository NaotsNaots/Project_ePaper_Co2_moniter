import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

try:
    import RPi.GPIO as GPIO
    from src.alarm_manager import AlarmManager
    from config import settings
except Exception as e:
    raise unittest.SkipTest(f"AlarmManager import failed: {e}")


class TestAlarmManagerRpi(unittest.TestCase):
    """Raspberry Pi execution tests for AlarmManager buzzer control."""

    @classmethod
    def setUpClass(cls):
        try:
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(settings.BUZZER_GPIO, GPIO.OUT, initial=GPIO.LOW)
        except Exception as e:
            raise unittest.SkipTest(f"GPIO setup failed: {e}")
        cls.manager = AlarmManager()

    @classmethod
    def tearDownClass(cls):
        try:
            GPIO.output(settings.BUZZER_GPIO, GPIO.LOW)
            GPIO.cleanup(settings.BUZZER_GPIO)
        except Exception:
            pass

    def test_trigger_alert_warning_does_not_raise(self):
        # warning: 2 beeps
        self.manager.trigger_alert('warning')

    def test_trigger_alert_critical_does_not_raise(self):
        # critical: 3 beeps
        self.manager.trigger_alert('critical')

    def test_stop_does_not_raise(self):
        self.manager.stop()


if __name__ == '__main__':
    unittest.main()

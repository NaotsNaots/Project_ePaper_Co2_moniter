import RPi.GPIO as GPIO
import time
from config.settings import BUZZER_GPIO, BUZZER_BEEP_DURATION, ALERT_BEEP_COUNT
from src.logger import Logger

logger = Logger(__name__)

class AlarmManager:
    """Control buzzer alerts via simple GPIO HIGH/LOW based on CO2 levels."""

    def __init__(self):
        self.buzzer_gpio = BUZZER_GPIO
        self.beep_duration = BUZZER_BEEP_DURATION / 1000.0
        self.beep_count = ALERT_BEEP_COUNT

    def trigger_alert(self, level):
        """Trigger buzzer for alert."""
        try:
            if level == 'critical':
                self._beep(self.beep_count)
            elif level == 'warning':
                self._beep(2)
            logger.info(f'Alert triggered: {level}')
        except Exception as e:
            logger.error(f'Alert trigger failed: {e}')

    def stop(self):
        """Stop buzzer."""
        try:
            GPIO.output(self.buzzer_gpio, GPIO.LOW)
            logger.info('Alert stopped')
        except Exception as e:
            logger.error(f'Stop alert failed: {e}')

    def _beep(self, times):
        """Beep buzzer n times with simple HIGH/LOW control."""
        try:
            for i in range(times):
                GPIO.output(self.buzzer_gpio, GPIO.HIGH)
                time.sleep(self.beep_duration)
                GPIO.output(self.buzzer_gpio, GPIO.LOW)
                if i < times - 1:
                    time.sleep(0.2)
            logger.debug(f'Beep sequence complete: {times} beeps')
        except Exception as e:
            logger.error(f'Beep failed: {e}')

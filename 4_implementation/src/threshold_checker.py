from config.settings import CO2_NORMAL, CO2_ELEVATED, CO2_HIGH, CO2_CRITICAL
from src.logger import Logger

logger = Logger(__name__)

class ThresholdChecker:
    """Evaluate CO2 levels and determine alert states."""

    def __init__(self):
        self.threshold_normal = CO2_NORMAL
        self.threshold_warning = CO2_ELEVATED
        self.threshold_critical = CO2_HIGH

    def check(self, co2_ppm):
        """Check CO2 level and return (is_alert, level_string)."""
        try:
            level = self._determine_level(co2_ppm)
            is_alert = level in ['warning', 'critical']
            logger.debug(f'CO2 check: {co2_ppm}ppm -> {level}')
            return (is_alert, level)
        except Exception as e:
            logger.error(f'Threshold check failed: {e}')
            return (False, 'unknown')

    def _determine_level(self, co2_ppm):
        """Determine CO2 level based on thresholds."""
        if co2_ppm < self.threshold_normal:
            return 'normal'
        elif co2_ppm < self.threshold_warning:
            return 'normal'
        elif co2_ppm < self.threshold_critical:
            return 'warning'
        else:
            return 'critical'

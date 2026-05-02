import time
from config.settings import (
    MEASUREMENT_INTERVAL, DISPLAY_REFRESH_INTERVAL
)
from src.logger import Logger
from src.sensor_driver import SensorDriver
from src.threshold_checker import ThresholdChecker
from src.display_driver import DisplayDriver
from src.alarm_manager import AlarmManager
from src.system_initializer import SystemInitializer

logger = Logger(__name__)

class EnvironmentMonitor:
    """Main application controller: reads sensors, checks thresholds, updates display."""

    def __init__(self):
        self.sensor_driver = SensorDriver()
        self.threshold_checker = ThresholdChecker()
        self.display_driver = DisplayDriver()
        self.alarm_manager = AlarmManager()
        self.initializer = SystemInitializer()

        self.last_sensor_time = 0
        self.last_display_time = 0
        self.measurement_interval = MEASUREMENT_INTERVAL
        self.display_interval = DISPLAY_REFRESH_INTERVAL

    def run(self):
        """Start the main monitoring loop."""
        logger.info('Starting Environment Monitor...')
        if not self.initializer.initialize():
            logger.error('Initialization failed, exiting')
            return

        try:
            self.sensor_driver.start_measurement()
            while True:
                self._main_loop()
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info('Shutdown requested')
        finally:
            self.cleanup()

    def _main_loop(self):
        """Single iteration of the monitoring loop."""
        current_time = time.time()

        # Periodic sensor read (every 5 seconds)
        if current_time - self.last_sensor_time >= 5:
            sensor_data = self._periodic_read_sensor()
            if sensor_data:
                is_alert, level = self._periodic_check_threshold(sensor_data)

                # Periodic display update (every DISPLAY_REFRESH_INTERVAL)
                if current_time - self.last_display_time >= self.display_interval:
                    self._periodic_update_display(sensor_data, is_alert, level)

    def _periodic_read_sensor(self):
        """Read sensor data periodically."""
        try:
            data = self.sensor_driver.get_data()
            self.last_sensor_time = time.time()
            return data
        except Exception as e:
            logger.error(f'Sensor read error: {e}')
            return None

    def _periodic_check_threshold(self, sensor_data):
        """Check CO2 threshold and determine alert status."""
        try:
            co2 = sensor_data.get('co2_ppm', 0)
            is_alert, level = self.threshold_checker.check(co2)
            return (is_alert, level)
        except Exception as e:
            logger.error(f'Threshold check error: {e}')
            return (False, 'unknown')

    def _periodic_update_display(self, sensor_data, is_alert, level):
        """Update display and handle alerts."""
        try:
            if is_alert:
                reason = f"CO2 High: {sensor_data['co2_ppm']}ppm"
                self.display_driver.render_alert(level, reason)
                self.alarm_manager.trigger_alert(level)
            else:
                self.display_driver.render_normal(sensor_data, level)
                self.alarm_manager.stop()

            self.display_driver.sleep()
            self.last_display_time = time.time()
            logger.info(f'Display updated: CO2={sensor_data["co2_ppm"]}ppm, Temp={sensor_data["temperature_c"]}°C, Humidity={sensor_data["humidity_percent"]}%, Alert={is_alert}')
        except Exception as e:
            logger.error(f'Display update error: {e}')

    def cleanup(self):
        """Clean up resources on shutdown."""
        logger.info('Cleaning up...')
        self.sensor_driver.stop_measurement()
        self.alarm_manager.stop()
        self.initializer.cleanup()

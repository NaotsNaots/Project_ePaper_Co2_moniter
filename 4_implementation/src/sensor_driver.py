from sensirion_i2c_driver import LinuxI2cTransceiver, I2cConnection, CrcCalculator
from sensirion_driver_adapters.i2c_adapter.i2c_channel import I2cChannel
from sensirion_i2c_scd4x.device import Scd4xDevice
import time
from config.settings import I2C_BUS, SCD41_ADDRESS, TEMPERATURE_OFFSET
from src.logger import Logger

logger = Logger(__name__)


class SensorDriver:
    """SCD41 CO2 sensor interface via I2C using Sensirion official library."""

    def __init__(self, i2c_bus=None, i2c_address=None):
        self.i2c_bus = i2c_bus or I2C_BUS
        self.i2c_address = i2c_address or SCD41_ADDRESS
        self.sensor = None
        self._initialize_sensor()

    def _initialize_sensor(self):
        """Initialize SCD41 sensor."""
        try:
            i2c_transceiver = LinuxI2cTransceiver(f'/dev/i2c-{self.i2c_bus}')
            channel = I2cChannel(
                I2cConnection(i2c_transceiver),
                slave_address=self.i2c_address,
                crc=CrcCalculator(8, 0x31, 0xff, 0x0)
            )
            self.sensor = Scd4xDevice(channel)
            self.i2c_transceiver = i2c_transceiver
            logger.info('SCD41 sensor initialized successfully')
        except Exception as e:
            logger.error(f'Failed to initialize SCD41 sensor: {e}')
            raise

    def get_data(self, timeout=10):
        """Read CO2, temperature, humidity from SCD41.

        Waits up to 'timeout' seconds for data to be ready.
        """
        if self.sensor is None:
            logger.error('Sensor not initialized')
            return None

        try:
            start_time = time.time()
            while time.time() - start_time < timeout:
                if self.sensor.get_data_ready_status():
                    co2, temperature, humidity = self.sensor.read_measurement()
                    data = {
                        'co2_ppm': int(co2.value),
                        'temperature_c': round(float(temperature.value) + TEMPERATURE_OFFSET, 2),
                        'humidity_percent': round(float(humidity.value), 2),
                        'timestamp': time.time()
                    }
                    logger.debug(f'Sensor data: CO2={data["co2_ppm"]}ppm, T={data["temperature_c"]}°C, H={data["humidity_percent"]}%')
                    return data
                time.sleep(0.1)

            logger.debug('Sensor data not ready after timeout')
            return None
        except Exception as e:
            logger.error(f'Sensor read failed: {e}')
            return None

    def start_measurement(self):
        """Start periodic measurement mode on SCD41."""
        if self.sensor is None:
            logger.error('Sensor not initialized')
            return

        try:
            self.sensor.wake_up()
            self.sensor.stop_periodic_measurement()
            time.sleep(0.5)
            self.sensor.start_periodic_measurement()
            logger.info('SCD41 periodic measurement started')
        except Exception as e:
            logger.error(f'Failed to start measurement: {e}')

    def stop_measurement(self):
        """Stop measurement mode on SCD41."""
        if self.sensor is None:
            logger.error('Sensor not initialized')
            return

        try:
            self.sensor.stop_periodic_measurement()
            logger.info('SCD41 measurement stopped')
        except Exception as e:
            logger.error(f'Failed to stop measurement: {e}')

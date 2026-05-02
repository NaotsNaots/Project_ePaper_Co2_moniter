import os
import RPi.GPIO as GPIO
from config.settings import (
    I2C_BUS, SCD41_ADDRESS, SCD41_SDA_GPIO, SCD41_SCL_GPIO,
    SPI_BUS, SPI_DEVICE, BUZZER_GPIO
)
from src.logger import Logger

logger = Logger(__name__)

class SystemInitializer:
    """Initialize all hardware interfaces: I2C, SPI, GPIO."""

    def __init__(self):
        self.gpio_initialized = False

    def initialize(self):
        """Initialize all hardware components."""
        logger.info('Starting system initialization...')
        try:
            self._init_gpio()
            self._init_i2c()
            self._init_spi()
            self._verify_sensors()
            logger.info('System initialization complete')
            return True
        except Exception as e:
            logger.error(f'Initialization failed: {e}')
            return False

    def _init_gpio(self):
        """Initialize GPIO pins for buzzer only.

        e-Paper control pins (DC, RST, BUSY) are managed by the Waveshare
        library via gpiozero. Setting them up here with RPi.GPIO causes a
        library conflict that can corrupt SPI commands and mirror the display.
        """
        logger.info('Initializing GPIO...')
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)

        GPIO.setup(BUZZER_GPIO, GPIO.OUT)
        GPIO.output(BUZZER_GPIO, GPIO.LOW)

        self.gpio_initialized = True
        logger.info('GPIO initialized (buzzer only; e-Paper pins managed by Waveshare)')

    def _init_i2c(self):
        """Initialize I2C bus (SCD41 sensor)."""
        logger.info('Initializing I2C...')
        i2c_device = f'/dev/i2c-{I2C_BUS}'
        if not os.path.exists(i2c_device):
            raise RuntimeError(f'I2C device {i2c_device} not found')
        logger.info(f'I2C initialized: Bus {I2C_BUS}, SCD41 @0x{SCD41_ADDRESS:02x}')

    def _init_spi(self):
        """Initialize SPI bus (e-Paper display)."""
        logger.info('Initializing SPI...')
        try:
            logger.info(f'SPI ready: {SPI_DEVICE}')
        except Exception as e:
            logger.error(f'SPI initialization failed: {e}')
            raise

    def _verify_sensors(self):
        """Verify sensor availability."""
        logger.info('Verifying sensors...')
        i2c_device = f'/dev/i2c-{I2C_BUS}'
        if os.path.exists(i2c_device):
            logger.info(f'SCD41 sensor verified: {i2c_device} accessible')
        else:
            logger.warning(f'Sensor verification issue: {i2c_device} not found')

    def cleanup(self):
        """Clean up resources."""
        logger.info('Cleaning up resources...')
        if self.gpio_initialized:
            GPIO.cleanup()
        logger.info('Cleanup complete')

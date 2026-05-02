"""
Configuration file for ePaper CO2 Monitor
Pin assignments and operational parameters
Based on: requirements/hardware_spec.md
"""
import os

# ==================== I2C Configuration ====================
I2C_BUS = 1
I2C_SPEED = 400000  # 400kHz standard mode

# SCD41 CO2 Sensor - I2C
SCD41_ADDRESS = 0x62
SCD41_SDA_GPIO = 2      # GPIO 2 (Physical Pin 3)
SCD41_SCL_GPIO = 3      # GPIO 3 (Physical Pin 5)

# ==================== SPI Configuration (e-Paper) ====================
SPI_BUS = 0
SPI_DEVICE = '/dev/spidev0.0'
SPI_SPEED = 4000000  # 4MHz

# e-Paper SPI Lines (Waveshare 2.9inch)
EPAPER_MOSI_GPIO = 10   # DIN - GPIO 10 (Physical Pin 19)
EPAPER_SCLK_GPIO = 11   # CLK - GPIO 11 (Physical Pin 23)
EPAPER_CS_GPIO = 8      # CS  - GPIO 8  (Physical Pin 24)

# e-Paper Control Lines
EPAPER_DC_GPIO = 25     # Data/Command - GPIO 25 (Physical Pin 22)
EPAPER_RST_GPIO = 17    # Reset        - GPIO 17 (Physical Pin 11)
EPAPER_BUSY_GPIO = 24   # Busy Signal  - GPIO 24 (Physical Pin 18)

# ==================== GPIO Pin Assignments ====================
# Buzzer Alert Signal (Passive Piezo - PWM driven)
BUZZER_GPIO = 4         # GPIO 4 (Physical Pin 7) - Direct GPIO drive via resistor

# ==================== Application Parameters ====================
CO2_THRESHOLD = 1000    # ppm - threshold for high CO2 alert
MEASUREMENT_INTERVAL = 60       # seconds (30s - 300s configurable)
DISPLAY_REFRESH_INTERVAL = 60   # seconds

# ==================== Sensor Configuration ====================
# SCD41 Measurement Mode
SCD41_MODE = 'measurement'  # 'measurement' or 'idle'
SCD41_MEASUREMENT_INTERVAL = 5  # seconds (default: periodic measurement)

# Temperature offset for SCD41 (Celsius)
TEMPERATURE_OFFSET = 0.0

# ==================== Display ====================
# e-Paper Display Model
EPD_MODEL = 'epd2in9_V2'

# Rotation angle (0, 90, 180, 270)
DISPLAY_ROTATION = 0

# Display dimensions (pixels)
EPD_WIDTH = 296
EPD_HEIGHT = 128

# Display sleep after update (seconds)
DISPLAY_SLEEP_TIME = 5

# ==================== Alerting ====================
# Buzzer beep duration (milliseconds)
BUZZER_BEEP_DURATION = 500  # Simple HIGH/LOW control (no PWM)

# Number of beeps for high CO2 alert
ALERT_BEEP_COUNT = 3

# ==================== Thresholds ====================
# CO2 Concentration Levels (ppm)
CO2_NORMAL = 400
CO2_ELEVATED = 800
CO2_HIGH = 1000
CO2_CRITICAL = 1200

# Temperature alert range (Celsius)
TEMP_MIN = -10
TEMP_MAX = 50

# Humidity alert range (%)
HUMIDITY_MIN = 10
HUMIDITY_MAX = 90

# ==================== Logging ====================
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR
LOG_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs', 'co2_monitor.log')

# ==================== Interface Protocols ====================
# I2C: Bus 1, Address 0x62 (SCD41)
# SPI: Bus 0, Device 0 (CE0)
# GPIO: Active High for Buzzer (5V logic)

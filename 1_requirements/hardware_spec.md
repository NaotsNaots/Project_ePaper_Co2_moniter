# Hardware Specification: Environment Monitor System

## 1. Pin Mapping (Raspberry Pi 40-pin Header)

| Device | Pin Name | RPi Pin (Physical) | BCM / GPIO | Function |
| :--- | :--- | :--- | :--- | :--- |
| **SCD41** | VCC | 1 | 3.3V | Power |
| | GND | 9 | Ground | Ground |
| | SDA | 3 | GPIO 2 | I2C Data |
| | SCL | 5 | GPIO 3 | I2C Clock |
| **e-Paper** | VCC | 17 | 3.3V | Power |
| | GND | 25 | Ground | Ground |
| | DIN | 19 | GPIO 10 | SPI MOSI |
| | CLK | 23 | GPIO 11 | SPI SCLK |
| | CS | 24 | GPIO 8 | SPI CE0 |
| | DC | 22 | GPIO 25 | Data/Command |
| | RST | 11 | GPIO 17 | Reset |
| | BUSY | 18 | GPIO 24 | Busy Signal |
| **Buzzer** | Positive (+) | 7 | GPIO 4 | Alert (Direct via Resistor) |
| | Negative (-) | 6 | Ground | Ground |

## 2. Interface Protocol
- **I2C:** Bus 1, Address 0x62 (SCD41)
- **SPI:** Bus 0, Device 0 (CE0)
- **GPIO:** Simple HIGH/LOW control for Buzzer (no PWM required)

## 3. Peripheral Hardware Detail
- **CO2 Sensor:** Sensirion SCD41 (Photoacoustic NDIR)
- **Display:** Waveshare 2.9inch e-Paper Module (296x128 pixels)
- **Buzzer:** Passive Piezo Buzzer (GPIO 4 direct drive, no resistor needed)

## 4. Important Notes for Implementation
- **Buzzer Logic:** Active-High (GPIO 4 = HIGH to Sound)
- **Buzzer Control:** Simple HIGH/LOW without PWM (direct GPIO)
- **Beep Duration:** 500ms per beep (optimized for audibility)
- **GPIO Current:** Direct drive ~16mA
- **SCD41:** I2C Bus 1, Address 0x62.
- **e-Paper:** SPI Bus 0, Device 0. 2.9inch 296x128 resolution.
